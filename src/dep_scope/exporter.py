"""
JSON report exporter.
"""

import json
from typing import Optional

from .models import ProjectReport, DependencyReport


def export_json_report(report: ProjectReport, output_path: str = "dep-scope-report.json"):
    """Export project report as JSON."""
    data = {
        "summary": {
            "directory": report.directory,
            "total_dependencies": report.total_dependencies,
            "direct_dependencies": report.direct_dependencies,
            "transitive_dependencies": report.transitive_dependencies,
            "total_issues": report.total_issues,
            "critical_issues": report.critical_issues,
            "high_issues": report.high_issues,
            "average_health_score": round(report.average_health_score, 1),
            "scan_timestamp": report.scan_timestamp,
        },
        "dependency_files": [
            {
                "path": f.path,
                "format": f.format,
                "dependency_count": len(f.dependencies),
            }
            for f in report.dependency_files
        ],
        "dependencies": [],
        "license_summary": report.license_summary,
    }

    for dep_report in report.dependency_reports:
        dep_data = {
            "name": dep_report.dependency.name,
            "version_spec": dep_report.dependency.version_spec,
            "health_score": round(dep_report.health_score.total, 1),
            "grade": dep_report.health_score.grade.value,
            "score_breakdown": {
                "freshness": round(dep_report.health_score.freshness, 1),
                "security": round(dep_report.health_score.security, 1),
                "popularity": round(dep_report.health_score.popularity, 1),
                "maintenance": round(dep_report.health_score.maintenance, 1),
                "license": round(dep_report.health_score.license_score, 1),
            },
            "vulnerabilities": [
                {
                    "id": v.id,
                    "summary": v.summary,
                    "severity": v.severity.value,
                    "fixed_version": v.fixed_version,
                    "url": v.url,
                }
                for v in dep_report.vulnerabilities
            ],
            "issues": [
                {
                    "code": i.code,
                    "message": i.message,
                    "severity": i.severity.value,
                    "suggestion": i.suggestion,
                }
                for i in dep_report.issues
            ],
        }

        if dep_report.metadata:
            dep_data["metadata"] = {
                "version": dep_report.metadata.version,
                "summary": dep_report.metadata.summary,
                "license": dep_report.metadata.license.spdx_id,
                "author": dep_report.metadata.author,
                "last_upload": dep_report.metadata.last_upload,
                "python_requires": dep_report.metadata.python_requires,
            }

        data["dependencies"].append(dep_data)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return output_path
