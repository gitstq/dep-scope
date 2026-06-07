"""
Core analysis engine - orchestrates the full dependency health analysis.
"""

import time
from datetime import datetime, timezone
from typing import Optional

from .models import (
    Dependency,
    DependencyFile,
    DependencyReport,
    HealthIssue,
    ProjectReport,
    Severity,
)
from .parsers import auto_detect_and_parse
from .pypi_client import PyPIClient
from .osv_client import check_vulnerabilities
from .scoring import calculate_health_score
from .tree import build_dependency_tree, detect_conflicts


class AnalysisEngine:
    """Main analysis engine that orchestrates dependency health analysis."""

    def __init__(
        self,
        check_vulnerabilities: bool = True,
        resolve_tree: bool = True,
        max_tree_depth: int = 3,
        offline_mode: bool = False,
    ):
        self.check_vulns = check_vulnerabilities
        self.resolve_tree = resolve_tree
        self.max_tree_depth = max_tree_depth
        self.offline_mode = offline_mode
        self.pypi_client = PyPIClient(cache_enabled=True)

    def analyze(self, directory: str, on_progress=None) -> ProjectReport:
        """
        Analyze all dependencies in the given directory.

        Args:
            directory: Path to the project directory
            on_progress: Optional callback(current, total, package_name)

        Returns:
            ProjectReport with complete analysis results
        """
        start_time = time.time()

        # Step 1: Parse dependency files
        dep_files = auto_detect_and_parse(directory)
        all_deps = []
        for df in dep_files:
            all_deps.extend(df.dependencies)

        # Deduplicate
        seen = set()
        unique_deps = []
        for dep in all_deps:
            if dep.normalized_name not in seen:
                seen.add(dep.normalized_name)
                unique_deps.append(dep)

        total = len(unique_deps)

        # Step 2: Analyze each dependency
        dep_reports = []
        for i, dep in enumerate(unique_deps):
            if on_progress:
                on_progress(i + 1, total, dep.name)

            report = self._analyze_dependency(dep)
            dep_reports.append(report)

        # Step 3: Build dependency tree (optional)
        tree = {}
        conflicts = []
        if self.resolve_tree and not self.offline_mode:
            tree = build_dependency_tree(unique_deps, max_depth=self.max_tree_depth)
            conflicts = detect_conflicts(tree)

            # Add conflict issues to reports
            for conflict in conflicts:
                issue = HealthIssue(
                    code=f"CONFLICT_{conflict['type'].upper()}",
                    message=conflict["message"],
                    severity=Severity.MEDIUM if conflict["type"] == "diamond" else Severity.HIGH,
                    dependency_name=conflict["package"],
                    details=f"Type: {conflict['type']}",
                )
                # Find matching report
                for dr in dep_reports:
                    if dr.dependency.normalized_name == conflict["package"].lower().replace("_", "-"):
                        dr.issues.append(issue)
                        break

        # Step 4: Build project report
        total_issues = sum(len(dr.issues) for dr in dep_reports)
        critical_issues = sum(
            1 for dr in dep_reports
            for issue in dr.issues
            if issue.severity == Severity.CRITICAL
        )
        high_issues = sum(
            1 for dr in dep_reports
            for issue in dr.issues
            if issue.severity == Severity.HIGH
        )

        avg_score = 0.0
        if dep_reports:
            avg_score = sum(dr.health_score.total for dr in dep_reports) / len(dep_reports)

        # License summary
        license_summary: dict[str, int] = {}
        for dr in dep_reports:
            if dr.metadata:
                lic = dr.metadata.license.spdx_id
                license_summary[lic] = license_summary.get(lic, 0) + 1

        elapsed = time.time() - start_time

        project_report = ProjectReport(
            directory=directory,
            dependency_files=dep_files,
            dependency_reports=dep_reports,
            total_dependencies=total,
            direct_dependencies=len(unique_deps),
            transitive_dependencies=sum(len(deps) for deps in tree.values()) if tree else 0,
            total_issues=total_issues,
            critical_issues=critical_issues,
            high_issues=high_issues,
            average_health_score=avg_score,
            license_summary=license_summary,
            scan_timestamp=datetime.now(timezone.utc).isoformat(),
        )

        return project_report

    def _analyze_dependency(self, dep: Dependency) -> DependencyReport:
        """Analyze a single dependency."""
        metadata = None
        vulnerabilities = []

        if not self.offline_mode:
            # Fetch PyPI metadata
            metadata = self.pypi_client.get_package_info(dep.name)

            # Check vulnerabilities (only if we have a version)
            if self.check_vulns:
                version = dep.pinned_version or (
                    metadata.version if metadata else None
                )
                if version:
                    vulnerabilities = check_vulnerabilities(dep.name, version)

        # Calculate health score
        health_score, issues = calculate_health_score(dep, metadata, vulnerabilities)

        return DependencyReport(
            dependency=dep,
            metadata=metadata,
            health_score=health_score,
            vulnerabilities=vulnerabilities,
            issues=issues,
        )
