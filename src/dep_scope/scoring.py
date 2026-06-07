"""
Health score calculator - compute health scores for dependencies.
"""

import time
from datetime import datetime, timezone
from typing import Optional

from .models import (
    Dependency,
    DependencyReport,
    HealthScore,
    HealthGrade,
    HealthIssue,
    Severity,
    LicenseRisk,
    PackageMetadata,
    VulnerabilityInfo,
)


def calculate_health_score(
    dependency: Dependency,
    metadata: Optional[PackageMetadata],
    vulnerabilities: list[VulnerabilityInfo],
) -> tuple[HealthScore, list[HealthIssue]]:
    """
    Calculate health score for a dependency.

    Returns:
        Tuple of (HealthScore, list of HealthIssues)
    """
    issues = []
    score = HealthScore()

    if metadata is None:
        # Package not found on PyPI
        issues.append(HealthIssue(
            code="PKG_NOT_FOUND",
            message=f"Package '{dependency.name}' not found on PyPI",
            severity=Severity.HIGH,
            dependency_name=dependency.name,
            details="The package could not be found on PyPI. It may be private, misspelled, or removed.",
            suggestion="Verify the package name is correct and the package is publicly available.",
        ))
        score.total = 10.0
        score.freshness = 0.0
        score.security = 0.0
        score.popularity = 0.0
        score.maintenance = 0.0
        score.license_score = 0.0
        score.grade = HealthGrade.CRITICAL
        return score, issues

    # 1. Freshness score (0-100)
    freshness_score, freshness_issues = _calc_freshness(metadata)
    score.freshness = freshness_score
    issues.extend(freshness_issues)

    # 2. Security score (0-100)
    security_score, security_issues = _calc_security(vulnerabilities)
    score.security = security_score
    issues.extend(security_issues)

    # 3. Popularity score (0-100)
    popularity_score = _calc_popularity(metadata)
    score.popularity = popularity_score

    # 4. Maintenance score (0-100)
    maintenance_score, maintenance_issues = _calc_maintenance(metadata)
    score.maintenance = maintenance_score
    issues.extend(maintenance_issues)

    # 5. License score (0-100)
    license_score, license_issues = _calc_license(metadata)
    score.license_score = license_score
    issues.extend(license_issues)

    # Calculate weighted total
    score.total = (
        score.freshness * 0.20 +
        score.security * 0.30 +
        score.popularity * 0.15 +
        score.maintenance * 0.20 +
        score.license_score * 0.15
    )

    # Determine grade
    score.grade = _score_to_grade(score.total)

    return score, issues


def _calc_freshness(metadata: PackageMetadata) -> tuple[float, list[HealthIssue]]:
    """Calculate freshness score based on last update time."""
    issues = []

    if not metadata.last_upload:
        return 50.0, issues

    try:
        upload_time = datetime.fromisoformat(metadata.last_upload.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        days_since_update = (now - upload_time).days
    except (ValueError, AttributeError):
        return 50.0, issues

    if days_since_update <= 30:
        score = 100.0
    elif days_since_update <= 90:
        score = 90.0
    elif days_since_update <= 180:
        score = 75.0
    elif days_since_update <= 365:
        score = 55.0
        issues.append(HealthIssue(
            code="STALE_PACKAGE",
            message=f"Package not updated in {days_since_update} days",
            severity=Severity.MEDIUM,
            dependency_name=metadata.name,
            details=f"Last upload was {days_since_update} days ago. The package may be unmaintained.",
            suggestion="Check if there's an actively maintained alternative.",
        ))
    elif days_since_update <= 730:
        score = 30.0
        issues.append(HealthIssue(
            code="VERY_STALE_PACKAGE",
            message=f"Package not updated in {days_since_update} days",
            severity=Severity.HIGH,
            dependency_name=metadata.name,
            details=f"Last upload was {days_since_update} days ago. The package may be abandoned.",
            suggestion="Consider finding an actively maintained alternative.",
        ))
    else:
        score = 10.0
        issues.append(HealthIssue(
            code="ABANDONED_PACKAGE",
            message=f"Package likely abandoned ({days_since_update} days since update)",
            severity=Severity.CRITICAL,
            dependency_name=metadata.name,
            details=f"No updates in over 2 years. The package is likely abandoned.",
            suggestion="Replace with an actively maintained alternative immediately.",
        ))

    return score, issues


def _calc_security(vulnerabilities: list[VulnerabilityInfo]) -> tuple[float, list[HealthIssue]]:
    """Calculate security score based on vulnerabilities."""
    issues = []

    if not vulnerabilities:
        return 100.0, issues

    score = 100.0
    for vuln in vulnerabilities:
        if vuln.severity == Severity.CRITICAL:
            score -= 40
            issues.append(HealthIssue(
                code="CRITICAL_VULN",
                message=f"Critical vulnerability: {vuln.id}",
                severity=Severity.CRITICAL,
                dependency_name=vuln.dependency_name if hasattr(vuln, 'dependency_name') else "",
                details=vuln.summary,
                suggestion=f"Upgrade to {vuln.fixed_version or 'latest version'} to fix.",
            ))
        elif vuln.severity == Severity.HIGH:
            score -= 25
            issues.append(HealthIssue(
                code="HIGH_VULN",
                message=f"High vulnerability: {vuln.id}",
                severity=Severity.HIGH,
                dependency_name=vuln.dependency_name if hasattr(vuln, 'dependency_name') else "",
                details=vuln.summary,
                suggestion=f"Upgrade to {vuln.fixed_version or 'latest version'} to fix.",
            ))
        elif vuln.severity == Severity.MEDIUM:
            score -= 15
            issues.append(HealthIssue(
                code="MEDIUM_VULN",
                message=f"Medium vulnerability: {vuln.id}",
                severity=Severity.MEDIUM,
                dependency_name=vuln.dependency_name if hasattr(vuln, 'dependency_name') else "",
                details=vuln.summary,
                suggestion=f"Upgrade to {vuln.fixed_version or 'latest version'} to fix.",
            ))
        else:
            score -= 5
            issues.append(HealthIssue(
                code="LOW_VULN",
                message=f"Low vulnerability: {vuln.id}",
                severity=Severity.LOW,
                dependency_name=vuln.dependency_name if hasattr(vuln, 'dependency_name') else "",
                details=vuln.summary,
                suggestion=f"Upgrade to {vuln.fixed_version or 'latest version'} to fix.",
            ))

    return max(0.0, score), issues


def _calc_popularity(metadata: PackageMetadata) -> float:
    """Estimate popularity from available metadata."""
    score = 50.0  # Base score

    # Check for GitHub URL (indicates open source with potential stars)
    urls = metadata.project_urls or {}
    if "GitHub" in str(urls) or "homepage" in str(urls).lower():
        score += 15

    # Check classifiers for maturity
    classifiers = metadata.classifiers or []
    for c in classifiers:
        if "Framework ::" in c:
            score += 10
        if "Topic :: Software Development" in c:
            score += 5
        if "Intended Audience ::" in c:
            score += 5

    # Has documentation URL
    if "Documentation" in str(urls):
        score += 10

    return min(100.0, score)


def _calc_maintenance(metadata: PackageMetadata) -> tuple[float, list[HealthIssue]]:
    """Calculate maintenance score."""
    issues = []
    score = 70.0  # Base score

    # Has author
    if metadata.author:
        score += 10

    # Has project URLs
    if metadata.project_urls:
        score += 5

    # Has python_requires (indicates modern packaging)
    if metadata.python_requires:
        score += 10

    # Has classifiers (indicates proper metadata)
    if metadata.classifiers:
        score += 5

    # Deprecated
    if metadata.is_deprecated:
        score -= 40
        issues.append(HealthIssue(
            code="DEPRECATED_PACKAGE",
            message=f"Package is marked as deprecated",
            severity=Severity.HIGH,
            dependency_name=metadata.name,
            details="This package has been marked as deprecated by its maintainer.",
            suggestion="Find and migrate to the recommended replacement.",
        ))

    # Archived
    if metadata.is_archived:
        score -= 50
        issues.append(HealthIssue(
            code="ARCHIVED_PACKAGE",
            message=f"Package is archived",
            severity=Severity.CRITICAL,
            dependency_name=metadata.name,
            details="This package has been archived and is no longer maintained.",
            suggestion="Replace with an actively maintained alternative immediately.",
        ))

    # No version pin
    if not metadata.version:
        score -= 10

    return max(0.0, min(100.0, score)), issues


def _calc_license(metadata: PackageMetadata) -> tuple[float, list[HealthIssue]]:
    """Calculate license score."""
    issues = []
    license_info = metadata.license

    if license_info.risk == LicenseRisk.UNKNOWN:
        score = 60.0
        issues.append(HealthIssue(
            code="UNKNOWN_LICENSE",
            message=f"License information unclear for '{metadata.name}'",
            severity=Severity.INFO,
            dependency_name=metadata.name,
            details="Could not determine the license type. The package may use a non-standard license.",
            suggestion="Review the package's license manually before use in production.",
        ))
    elif license_info.risk == LicenseRisk.SAFE:
        score = 100.0
    elif license_info.risk == LicenseRisk.CAUTION:
        score = 70.0
        issues.append(HealthIssue(
            code="CAUTION_LICENSE",
            message=f"Package uses a weak-copyleft license: {license_info.spdx_id}",
            severity=Severity.INFO,
            dependency_name=metadata.name,
            details=f"The {license_info.name} has some copyleft provisions. Review usage terms.",
            suggestion="Ensure your project's license is compatible.",
        ))
    elif license_info.risk == LicenseRisk.RISKY:
        score = 30.0
        issues.append(HealthIssue(
            code="COPLEFT_LICENSE",
            message=f"Package uses a strong-copyleft license: {license_info.spdx_id}",
            severity=Severity.HIGH,
            dependency_name=metadata.name,
            details=f"The {license_info.name} requires derivative works to use the same license. This may be incompatible with your project.",
            suggestion="If your project is not GPL/AGPL, using this package may require licensing your entire project under the same terms.",
        ))
    else:
        score = 50.0

    return score, issues


def _score_to_grade(score: float) -> HealthGrade:
    """Convert numeric score to letter grade."""
    if score >= 90:
        return HealthGrade.EXCELLENT
    elif score >= 75:
        return HealthGrade.GOOD
    elif score >= 60:
        return HealthGrade.FAIR
    elif score >= 40:
        return HealthGrade.POOR
    else:
        return HealthGrade.CRITICAL
