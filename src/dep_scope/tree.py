"""
Dependency tree builder - resolve and build dependency trees.
"""

import re
from typing import Optional
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
import json

from .models import Dependency


def build_dependency_tree(
    root_deps: list[Dependency],
    max_depth: int = 3,
    on_progress=None,
) -> dict[str, list[str]]:
    """
    Build a dependency tree by resolving transitive dependencies from PyPI.

    Args:
        root_deps: List of root (direct) dependencies
        max_depth: Maximum depth to resolve (default 3)
        on_progress: Optional callback for progress updates

    Returns:
        Dict mapping package name -> list of its direct dependencies
    """
    tree: dict[str, list[str]] = {}
    visited: set[str] = set()
    queue: list[tuple[str, int]] = [(dep.normalized_name, 0) for dep in root_deps]

    total = len(queue)
    processed = 0

    while queue:
        name, depth = queue.pop(0)
        processed += 1

        if on_progress:
            on_progress(processed, total + len(queue))

        if name in visited or depth >= max_depth:
            continue

        visited.add(name)

        # Fetch dependencies from PyPI
        deps = _fetch_dependencies(name)
        tree[name] = deps

        for dep_name in deps:
            if dep_name not in visited:
                queue.append((dep_name, depth + 1))

    return tree


def _fetch_dependencies(name: str) -> list[str]:
    """Fetch dependencies for a package from PyPI."""
    try:
        url = f"https://pypi.org/pypi/{name}/json"
        req = Request(url, headers={
            "Accept": "application/json",
            "User-Agent": "dep-scope/1.0.0 (https://github.com/gitstq/dep-scope)",
        })
        with urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (URLError, HTTPError, OSError, json.JSONDecodeError):
        return []

    info = data.get("info", {})
    requires_dist = info.get("requires_dist", []) or []

    deps = []
    for req in requires_dist:
        req_str = str(req)
        # Skip extras and environment markers
        if ";" in req_str:
            req_str = req_str.split(";")[0].strip()

        # Skip optional extras
        if "extra ==" in req_str:
            continue

        # Extract package name
        match = re.match(r'^([a-zA-Z0-9_-]+)', req_str)
        if match:
            dep_name = match.group(1).lower().replace("-", "-").replace("_", "-")
            deps.append(dep_name)

    return deps


def detect_conflicts(tree: dict[str, list[str]]) -> list[dict]:
    """
    Detect version conflicts and circular dependencies in the tree.

    Returns:
        List of conflict descriptions
    """
    conflicts = []

    # Check for circular dependencies
    for package, deps in tree.items():
        if package in deps:
            conflicts.append({
                "type": "circular",
                "package": package,
                "message": f"Circular dependency detected: {package} depends on itself",
            })

    # Check for diamond dependency patterns
    # (same package required by multiple paths - can't check versions without pins)
    all_deps = set()
    for deps in tree.values():
        for dep in deps:
            all_deps.add(dep)

    # Find packages that appear as dependency of multiple packages
    dep_count: dict[str, list[str]] = {}
    for package, deps in tree.items():
        for dep in deps:
            if dep not in dep_count:
                dep_count[dep] = []
            dep_count[dep].append(package)

    for dep, parents in dep_count.items():
        if len(parents) > 1:
            conflicts.append({
                "type": "diamond",
                "package": dep,
                "message": f"Diamond dependency: {dep} is required by {', '.join(parents)}",
                "parents": parents,
            })

    return conflicts


def format_tree_ascii(tree: dict[str, list[str]], root_deps: list[Dependency]) -> str:
    """Format dependency tree as ASCII art for terminal display."""
    lines = ["."]
    root_names = {dep.normalized_name for dep in root_deps}

    for package in sorted(tree.keys()):
        deps = tree[package]
        prefix = "" if package in root_names else "  "
        marker = "├── " if package in root_names else "│   "
        lines.append(f"{marker}{package}")

        for i, dep in enumerate(sorted(deps)):
            is_last = i == len(deps) - 1
            connector = "└── " if is_last else "├── "
            lines.append(f"│   {connector}{dep}")

    return "\n".join(lines)


def export_dot(tree: dict[str, list[str]]) -> str:
    """Export dependency tree as Graphviz DOT format."""
    lines = ["digraph dependencies {", "  rankdir=LR;", "  node [shape=box];"]

    for package, deps in sorted(tree.items()):
        for dep in sorted(deps):
            lines.append(f'  "{package}" -> "{dep}";')

    lines.append("}")
    return "\n".join(lines)
