"""
SARIF report generator for CI/CD integration.
"""

import json
from datetime import datetime, timezone
from typing import Optional

from .models import (
    DependencyReport,
    HealthIssue,
    ProjectReport,
    Severity,
)


# Map our severity to SARIF severity levels
SEVERITY_MAP = {
    Severity.CRITICAL: "error",
    Severity.HIGH: "error",
    Severity.MEDIUM: "warning",
    Severity.LOW: "note",
    Severity.INFO: "note",
}


def generate_sarif(report: ProjectReport, tool_version: str = "1.0.0") -> dict:
    """
    Generate a SARIF (Static Analysis Results Interchange Format) report.

    SARIF is supported by GitHub Code Scanning, Azure DevOps, and other CI/CD tools.
    """
    rules = []
    results = []

    for dep_report in report.dependency_reports:
        for issue in dep_report.issues:
            rule_id = f"DEP-{issue.code}"
            rules.append({
                "id": rule_id,
                "name": issue.code,
                "shortDescription": {
                    "text": issue.message,
                },
                "fullDescription": {
                    "text": issue.details,
                },
                "helpUri": "https://github.com/gitstq/dep-scope#readme",
                "properties": {
                    "severity": issue.severity.value,
                    "dependency": issue.dependency_name,
                },
            })

            results.append({
                "ruleId": rule_id,
                "level": SEVERITY_MAP.get(issue.severity, "warning"),
                "message": {
                    "text": issue.message,
                },
                "properties": {
                    "dependency": issue.dependency_name,
                    "suggestion": issue.suggestion,
                },
            })

    sarif = {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/main/sarif-2.1/schema/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "dep-scope",
                        "version": tool_version,
                        "informationUri": "https://github.com/gitstq/dep-scope",
                        "rules": rules,
                    },
                },
                "results": results,
                "invocations": [
                    {
                        "executionSuccessful": True,
                        "startTimeUtc": report.scan_timestamp,
                    },
                ],
            },
        ],
    }

    return sarif


def write_sarif(report: ProjectReport, output_path: str = "dep-scope-report.sarif"):
    """Write SARIF report to file."""
    sarif = generate_sarif(report)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(sarif, f, indent=2, ensure_ascii=False)
    return output_path
