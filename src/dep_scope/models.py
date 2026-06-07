"""
Data models for dep-scope.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Severity(str, Enum):
    """Issue severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class LicenseRisk(str, Enum):
    """License compatibility risk levels."""
    SAFE = "safe"
    CAUTION = "caution"
    RISKY = "risky"
    UNKNOWN = "unknown"


class HealthGrade(str, Enum):
    """Dependency health grade."""
    EXCELLENT = "A"
    GOOD = "B"
    FAIR = "C"
    POOR = "D"
    CRITICAL = "F"


@dataclass
class Dependency:
    """Represents a single dependency."""
    name: str
    version_spec: str = "*"
    pinned_version: Optional[str] = None
    extras: list[str] = field(default_factory=list)
    is_direct: bool = True
    is_dev: bool = False

    @property
    def normalized_name(self) -> str:
        """PEP 503 normalized name."""
        return re.sub(r"[-_.]+", "-", self.name).lower()

    def __hash__(self):
        return hash(self.normalized_name)

    def __eq__(self, other):
        if isinstance(other, Dependency):
            return self.normalized_name == other.normalized_name
        return False


# Need re for normalized_name
import re


@dataclass
class DependencyFile:
    """Represents a parsed dependency file."""
    path: str
    format: str
    dependencies: list[Dependency] = field(default_factory=list)


@dataclass
class VulnerabilityInfo:
    """Information about a known vulnerability."""
    id: str
    summary: str
    severity: Severity
    affected_versions: str
    fixed_version: Optional[str] = None
    url: str = ""
    source: str = ""


@dataclass
class LicenseInfo:
    """License information for a package."""
    spdx_id: str = "UNKNOWN"
    name: str = "Unknown"
    risk: LicenseRisk = LicenseRisk.UNKNOWN
    is_copyleft: bool = False
    url: str = ""


@dataclass
class PackageMetadata:
    """Metadata fetched from PyPI for a package."""
    name: str
    version: str = ""
    summary: str = ""
    license: LicenseInfo = field(default_factory=LicenseInfo)
    author: str = ""
    last_upload: str = ""
    project_urls: dict[str, str] = field(default_factory=dict)
    python_requires: str = ""
    classifiers: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    is_archived: bool = False
    is_deprecated: bool = False


@dataclass
class HealthIssue:
    """A single health issue found during analysis."""
    code: str
    message: str
    severity: Severity
    dependency_name: str
    details: str = ""
    suggestion: str = ""


@dataclass
class HealthScore:
    """Health score breakdown for a dependency."""
    total: float = 100.0
    freshness: float = 100.0  # How recently updated
    security: float = 100.0   # Known vulnerabilities
    popularity: float = 100.0  # Download count / stars
    maintenance: float = 100.0  # Maintainer activity
    license_score: float = 100.0  # License compatibility
    grade: HealthGrade = HealthGrade.EXCELLENT


@dataclass
class DependencyReport:
    """Complete analysis report for a single dependency."""
    dependency: Dependency
    metadata: Optional[PackageMetadata] = None
    health_score: HealthScore = field(default_factory=HealthScore)
    vulnerabilities: list[VulnerabilityInfo] = field(default_factory=list)
    issues: list[HealthIssue] = field(default_factory=list)
    transitive_deps: list[str] = field(default_factory=list)
    depth: int = 0


@dataclass
class ProjectReport:
    """Complete analysis report for a project."""
    directory: str
    dependency_files: list[DependencyFile] = field(default_factory=list)
    dependency_reports: list[DependencyReport] = field(default_factory=list)
    total_dependencies: int = 0
    direct_dependencies: int = 0
    transitive_dependencies: int = 0
    total_issues: int = 0
    critical_issues: int = 0
    high_issues: int = 0
    average_health_score: float = 0.0
    license_summary: dict[str, int] = field(default_factory=dict)
    scan_timestamp: str = ""
