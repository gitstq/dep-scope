"""
Dependency file parsers - support multiple Python dependency formats.

Supported formats:
- requirements.txt
- pyproject.toml (PEP 621)
- setup.py / setup.cfg
- Pipfile
- poetry.lock
- uv.lock
"""

import os
import re
import json
from pathlib import Path
from typing import Optional

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib  # type: ignore
    except ImportError:
        tomllib = None  # type: ignore

from .models import Dependency, DependencyFile


def parse_requirements(path: str) -> list[Dependency]:
    """Parse requirements.txt style files."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    content = filepath.read_text(encoding="utf-8")
    lines = content.splitlines()

    for line in lines:
        line = line.strip()
        # Skip comments, empty lines, options
        if not line or line.startswith("#") or line.startswith("-"):
            continue

        # Handle inline comments
        if " #" in line:
            line = line.split(" #")[0].strip()

        # Handle environment markers
        if ";" in line:
            line = line.split(";")[0].strip()

        dep = _parse_line_to_dep(line)
        if dep:
            deps.append(dep)

    return deps


def parse_pyproject(path: str) -> list[Dependency]:
    """Parse pyproject.toml for dependencies."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    if tomllib is None:
        return deps

    content = filepath.read_text(encoding="utf-8")
    data = tomllib.loads(content)

    # PEP 621 dependencies
    project = data.get("project", {})
    raw_deps = project.get("dependencies", [])
    raw_optional = project.get("optional-dependencies", {})

    for dep_str in raw_deps:
        dep = _parse_line_to_dep(dep_str)
        if dep:
            deps.append(dep)

    # Optional dependencies
    for group, group_deps in raw_optional.items():
        for dep_str in group_deps:
            dep = _parse_line_to_dep(dep_str)
            if dep:
                dep.extras = [group]
                deps.append(dep)

    # Poetry style
    poetry = data.get("tool", {}).get("poetry", {})
    if poetry:
        poetry_deps = poetry.get("dependencies", {})
        for name, spec in poetry_deps.items():
            if isinstance(spec, dict):
                version = spec.get("version", "*")
                extras = spec.get("extras", [])
                dep = Dependency(name=name, version_spec=version, extras=extras)
            else:
                dep = Dependency(name=name, version_spec=str(spec))
            deps.append(dep)

    return deps


def parse_setup_py(path: str) -> list[Dependency]:
    """Parse setup.py install_requires."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    content = filepath.read_text(encoding="utf-8")

    # Simple regex extraction for install_requires
    match = re.search(r'install_requires\s*=\s*\[(.*?)\]', content, re.DOTALL)
    if match:
        reqs_str = match.group(1)
        for line in reqs_str.split(","):
            line = line.strip().strip("'\"")
            dep = _parse_line_to_dep(line)
            if dep:
                deps.append(dep)

    return deps


def parse_setup_cfg(path: str) -> list[Dependency]:
    """Parse setup.cfg install_requires."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    content = filepath.read_text(encoding="utf-8")

    in_install_requires = False
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("[options]"):
            in_install_requires = True
            continue
        if line.startswith("[") and in_install_requires:
            break
        if in_install_requires and line.startswith("install_requires"):
            match = re.search(r'=\s*(.*)', line)
            if match:
                reqs_str = match.group(1).strip()
                if reqs_str.startswith("["):
                    reqs_str = reqs_str.strip("[]")
                    for item in reqs_str.split("\n"):
                        item = item.strip().strip("'\"")
                        dep = _parse_line_to_dep(item)
                        if dep:
                            deps.append(dep)
            continue

    return deps


def parse_pipfile(path: str) -> list[Dependency]:
    """Parse Pipfile [packages] section."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    if tomllib is None:
        return deps

    content = filepath.read_text(encoding="utf-8")
    data = tomllib.loads(content)

    packages = data.get("packages", {})
    for name, spec in packages.items():
        if isinstance(spec, str):
            dep = Dependency(name=name, version_spec=spec)
        else:
            dep = Dependency(name=name, version_spec="*")
        deps.append(dep)

    return deps


def parse_poetry_lock(path: str) -> list[Dependency]:
    """Parse poetry.lock for pinned dependencies."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    if tomllib is None:
        return deps

    content = filepath.read_text(encoding="utf-8")
    data = tomllib.loads(content)

    for package in data.get("package", []):
        name = package.get("name", "")
        version = package.get("version", "")
        if name and version:
            dep = Dependency(
                name=name,
                version_spec=f"=={version}",
                pinned_version=version,
            )
            deps.append(dep)

    return deps


def parse_uv_lock(path: str) -> list[Dependency]:
    """Parse uv.lock for pinned dependencies."""
    deps = []
    filepath = Path(path)

    if not filepath.exists():
        return deps

    content = filepath.read_text(encoding="utf-8")
    data = json.loads(content)

    for package in data.get("package", []):
        name = package.get("name", "")
        version = package.get("version", "")
        if name and version:
            dep = Dependency(
                name=name,
                version_spec=f"=={version}",
                pinned_version=version,
            )
            deps.append(dep)

    return deps


def _parse_line_to_dep(line: str) -> Optional[Dependency]:
    """Parse a single dependency line into a Dependency object."""
    line = line.strip()
    if not line:
        return None

    # Extract extras: package[extra1,extra2]>=1.0
    extras_match = re.match(r'^([a-zA-Z0-9_-]+)\[([^\]]+)\](.*)', line)
    if extras_match:
        name = extras_match.group(1)
        extras = [e.strip() for e in extras_match.group(2).split(",")]
        version_spec = extras_match.group(3).strip()
        return Dependency(name=name, version_spec=version_spec or "*", extras=extras)

    # Normal: package>=1.0,<2.0
    match = re.match(r'^([a-zA-Z0-9_-]+)(.*)', line)
    if match:
        name = match.group(1)
        version_spec = match.group(2).strip()
        return Dependency(name=name, version_spec=version_spec or "*")

    return None


# Registry of parsers
PARSERS = {
    "requirements.txt": parse_requirements,
    "pyproject.toml": parse_pyproject,
    "setup.py": parse_setup_py,
    "setup.cfg": parse_setup_cfg,
    "Pipfile": parse_pipfile,
    "poetry.lock": parse_poetry_lock,
    "uv.lock": parse_uv_lock,
}

# Also try requirements files with patterns
REQUIREMENTS_PATTERNS = [
    "requirements.txt",
    "requirements-dev.txt",
    "requirements/prod.txt",
    "requirements/dev.txt",
]


def auto_detect_and_parse(directory: str) -> list[DependencyFile]:
    """Auto-detect dependency files in a directory and parse them."""
    results = []
    dirpath = Path(directory)

    if not dirpath.exists():
        return results

    # Check for standard files
    for filename, parser in PARSERS.items():
        filepath = dirpath / filename
        if filepath.exists():
            deps = parser(str(filepath))
            if deps:
                results.append(DependencyFile(
                    path=str(filepath),
                    format=filename,
                    dependencies=deps,
                ))

    # Check for requirements patterns
    for pattern in REQUIREMENTS_PATTERNS:
        if pattern == "requirements.txt":
            continue  # Already checked
        filepath = dirpath / pattern
        if filepath.exists():
            deps = parse_requirements(str(filepath))
            if deps:
                results.append(DependencyFile(
                    path=str(filepath),
                    format=pattern,
                    dependencies=deps,
                ))

    # Check for requirements/*.txt
    req_dir = dirpath / "requirements"
    if req_dir.is_dir():
        for req_file in sorted(req_dir.glob("*.txt")):
            deps = parse_requirements(str(req_file))
            if deps:
                results.append(DependencyFile(
                    path=str(req_file),
                    format=f"requirements/{req_file.name}",
                    dependencies=deps,
                ))

    return results
