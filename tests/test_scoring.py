"""Tests for dep-scope scoring engine."""
import pytest
from datetime import datetime, timezone

from dep_scope.models import (
    Dependency,
    PackageMetadata,
    LicenseInfo,
    LicenseRisk,
    HealthGrade,
    Severity,
    VulnerabilityInfo,
)
from dep_scope.scoring import calculate_health_score, _score_to_grade


class TestScoreToGrade:
    def test_excellent(self):
        assert _score_to_grade(95) == HealthGrade.EXCELLENT
        assert _score_to_grade(90) == HealthGrade.EXCELLENT

    def test_good(self):
        assert _score_to_grade(85) == HealthGrade.GOOD
        assert _score_to_grade(75) == HealthGrade.GOOD

    def test_fair(self):
        assert _score_to_grade(70) == HealthGrade.FAIR
        assert _score_to_grade(60) == HealthGrade.FAIR

    def test_poor(self):
        assert _score_to_grade(50) == HealthGrade.POOR
        assert _score_to_grade(40) == HealthGrade.POOR

    def test_critical(self):
        assert _score_to_grade(30) == HealthGrade.CRITICAL
        assert _score_to_grade(0) == HealthGrade.CRITICAL


class TestCalculateHealthScore:
    def _make_metadata(self, **kwargs):
        defaults = {
            "name": "test-package",
            "version": "1.0.0",
            "summary": "Test package",
            "author": "Test Author",
            "last_upload": datetime.now(timezone.utc).isoformat(),
            "classifiers": ["Programming Language :: Python :: 3"],
            "project_urls": {"Homepage": "https://example.com"},
        }
        defaults.update(kwargs)
        return PackageMetadata(**defaults)

    def test_healthy_package(self):
        dep = Dependency(name="healthy-package", version_spec=">=1.0")
        metadata = self._make_metadata(
            license=LicenseInfo(spdx_id="MIT", risk=LicenseRisk.SAFE),
        )
        score, issues = calculate_health_score(dep, metadata, [])
        assert score.total >= 70
        assert score.grade in (HealthGrade.EXCELLENT, HealthGrade.GOOD, HealthGrade.FAIR)

    def test_package_not_found(self):
        dep = Dependency(name="nonexistent-pkg-xyz-123", version_spec=">=1.0")
        score, issues = calculate_health_score(dep, None, [])
        assert score.total <= 20
        assert score.grade == HealthGrade.CRITICAL
        assert any(i.code == "PKG_NOT_FOUND" for i in issues)

    def test_vulnerability_reduces_score(self):
        dep = Dependency(name="vuln-package", version_spec="==1.0.0")
        metadata = self._make_metadata()
        vulns = [
            VulnerabilityInfo(
                id="CVE-2024-12345",
                summary="Critical RCE",
                severity=Severity.CRITICAL,
                affected_versions="<=1.0.0",
                fixed_version="1.0.1",
            )
        ]
        score, issues = calculate_health_score(dep, metadata, vulns)
        assert score.security < 100
        assert any(i.code == "CRITICAL_VULN" for i in issues)

    def test_copyleft_license_warning(self):
        dep = Dependency(name="gpl-package", version_spec=">=1.0")
        metadata = self._make_metadata(
            license=LicenseInfo(spdx_id="GPL-3.0", risk=LicenseRisk.RISKY, is_copyleft=True),
        )
        score, issues = calculate_health_score(dep, metadata, [])
        assert score.license_score < 100
        assert any(i.code == "COPLEFT_LICENSE" for i in issues)


class TestLicenseClassification:
    def test_mit_is_safe(self):
        from dep_scope.pypi_client import classify_license, LicenseRisk
        info = classify_license("MIT")
        assert info.risk == LicenseRisk.SAFE
        assert not info.is_copyleft

    def test_gpl_is_risky(self):
        from dep_scope.pypi_client import classify_license, LicenseRisk
        info = classify_license("GPL-3.0")
        assert info.risk == LicenseRisk.RISKY
        assert info.is_copyleft

    def test_apache_is_safe(self):
        from dep_scope.pypi_client import classify_license, LicenseRisk
        info = classify_license("Apache-2.0")
        assert info.risk == LicenseRisk.SAFE
        assert not info.is_copyleft

    def test_mpl_is_caution(self):
        from dep_scope.pypi_client import classify_license, LicenseRisk
        info = classify_license("MPL-2.0")
        assert info.risk == LicenseRisk.CAUTION

    def test_unknown_license(self):
        from dep_scope.pypi_client import classify_license, LicenseRisk
        info = classify_license("SomeCustom-1.0")
        assert info.risk == LicenseRisk.UNKNOWN
