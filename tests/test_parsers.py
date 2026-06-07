"""Tests for dep-scope parsers."""
import os
import pytest
from pathlib import Path

from dep_scope.parsers import (
    parse_requirements,
    parse_pyproject,
    parse_setup_py,
    parse_setup_cfg,
    parse_pipfile,
    parse_poetry_lock,
    parse_uv_lock,
    auto_detect_and_parse,
    _parse_line_to_dep,
)
from dep_scope.models import Dependency


FIXTURES = Path(__file__).parent / "fixtures"


class TestParseLineToDep:
    def test_simple_name(self):
        dep = _parse_line_to_dep("requests")
        assert dep is not None
        assert dep.name == "requests"
        assert dep.version_spec == "*"

    def test_name_with_version(self):
        dep = _parse_line_to_dep("requests>=2.28.0")
        assert dep is not None
        assert dep.name == "requests"
        assert dep.version_spec == ">=2.28.0"

    def test_name_with_extras(self):
        dep = _parse_line_to_dep("requests[security]>=2.28.0")
        assert dep is not None
        assert dep.name == "requests"
        assert dep.extras == ["security"]
        assert dep.version_spec == ">=2.28.0"

    def test_name_with_complex_version(self):
        dep = _parse_line_to_dep("django>=3.2,<4.0,!=3.2.1")
        assert dep is not None
        assert dep.name == "django"
        assert dep.version_spec == ">=3.2,<4.0,!=3.2.1"

    def test_empty_line(self):
        assert _parse_line_to_dep("") is None

    def test_comment_line(self):
        assert _parse_line_to_dep("# this is a comment") is None


class TestParseRequirements:
    def test_basic_requirements(self):
        path = FIXTURES / "requirements_basic.txt"
        deps = parse_requirements(str(path))
        assert len(deps) == 4
        names = {d.name for d in deps}
        assert "requests" in names
        assert "flask" in names
        assert "numpy" in names
        assert "django" in names

    def test_comments_and_blanks(self):
        path = FIXTURES / "requirements_basic.txt"
        deps = parse_requirements(str(path))
        # Should skip comments and blank lines
        assert all(d.name for d in deps)

    def test_nonexistent_file(self):
        deps = parse_requirements("/nonexistent/file.txt")
        assert deps == []


class TestParsePyproject:
    def test_pep621_dependencies(self):
        path = FIXTURES / "pyproject_basic.toml"
        deps = parse_pyproject(str(path))
        assert len(deps) >= 2
        names = {d.name for d in deps}
        assert "requests" in names
        assert "flask" in names

    def test_nonexistent_file(self):
        deps = parse_pyproject("/nonexistent/pyproject.toml")
        assert deps == []


class TestParseSetupPy:
    def test_basic_setup_py(self):
        path = FIXTURES / "setup_basic.py"
        deps = parse_setup_py(str(path))
        assert len(deps) >= 1
        names = {d.name for d in deps}
        assert "requests" in names


class TestAutoDetect:
    def test_auto_detect(self):
        dirpath = FIXTURES / "project"
        results = auto_detect_and_parse(str(dirpath))
        assert len(results) >= 1
        formats = {r.format for r in results}
        assert "requirements.txt" in formats or "pyproject.toml" in formats

    def test_empty_directory(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            results = auto_detect_and_parse(tmpdir)
            assert results == []


class TestDependencyModel:
    def test_normalized_name(self):
        dep = Dependency(name="My_Package", version_spec=">=1.0")
        assert dep.normalized_name == "my-package"

    def test_equality(self):
        dep1 = Dependency(name="my-package", version_spec=">=1.0")
        dep2 = Dependency(name="my_package", version_spec=">=2.0")
        assert dep1 == dep2

    def test_hash(self):
        dep1 = Dependency(name="my-package")
        dep2 = Dependency(name="my_package")
        assert hash(dep1) == hash(dep2)
