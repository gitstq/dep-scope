"""
OSV (Open Source Vulnerabilities) client for vulnerability checking.
Uses the OSV API: https://osv.dev/
"""

import json
from typing import Optional
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

from .models import VulnerabilityInfo, Severity


OSV_API_URL = "https://api.osv.dev/v1"


def _request_json(url: str, payload: Optional[dict] = None) -> Optional[dict]:
    """Make a request to the OSV API."""
    import urllib.request
    try:
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            req = Request(url, data=data, headers={
                "Content-Type": "application/json",
                "User-Agent": "dep-scope/1.0.0 (https://github.com/gitstq/dep-scope)",
            })
        else:
            req = Request(url, headers={
                "Accept": "application/json",
                "User-Agent": "dep-scope/1.0.0 (https://github.com/gitstq/dep-scope)",
            })
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (URLError, HTTPError, json.JSONDecodeError, OSError):
        return None


def check_vulnerabilities(package_name: str, version: str) -> list[VulnerabilityInfo]:
    """
    Check for known vulnerabilities in a package version using OSV API.

    Args:
        package_name: The package name (PyPI)
        version: The installed/pinned version

    Returns:
        List of VulnerabilityInfo objects
    """
    if not package_name or not version:
        return []

    # OSV uses ecosystem-specific package identifiers
    # For PyPI: {"package": {"name": "pkg-name", "ecosystem": "PyPI"}, "version": "1.0.0"}
    payload = {
        "version": version,
        "package": {
            "name": package_name.lower(),
            "ecosystem": "PyPI",
        },
    }

    result = _request_json(f"{OSV_API_URL}/query", payload)
    if not result:
        return []

    vulns = []
    for vuln in result.get("vulns", []):
        severity = _extract_severity(vuln)
        vulns.append(VulnerabilityInfo(
            id=vuln.get("id", "UNKNOWN"),
            summary=vuln.get("summary", "") or vuln.get("details", "")[:200],
            severity=severity,
            affected_versions=_get_affected_versions(vuln),
            fixed_version=_get_fixed_version(vuln),
            url=vuln.get("url", "") or f"https://osv.dev/vulnerability/{vuln.get('id', '')}",
            source="OSV",
        ))

    return vulns


def _extract_severity(vuln: dict) -> Severity:
    """Extract severity from OSV vulnerability data."""
    # Check database_specific severity
    db_specific = vuln.get("database_specific", {})
    severity_str = db_specific.get("severity", "")

    if severity_str:
        severity_upper = severity_str.upper()
        if "CRITICAL" in severity_upper:
            return Severity.CRITICAL
        if "HIGH" in severity_upper:
            return Severity.HIGH
        if "MEDIUM" in severity_upper:
            return Severity.MEDIUM
        if "LOW" in severity_upper:
            return Severity.LOW

    # Check severity field
    for sev_item in vuln.get("severity", []):
        score = sev_item.get("score", "")
        if "CRITICAL" in score.upper():
            return Severity.CRITICAL
        if "HIGH" in score.upper():
            return Severity.HIGH
        if "MEDIUM" in score.upper():
            return Severity.MEDIUM
        if "LOW" in score.upper():
            return Severity.LOW

    # Default based on whether it has a fix
    if _get_fixed_version(vuln):
        return Severity.MEDIUM
    return Severity.HIGH


def _get_affected_versions(vuln: dict) -> str:
    """Get affected version range from vulnerability."""
    affected = vuln.get("affected", [])
    if not affected:
        return "*"

    ranges = affected[0].get("ranges", [])
    if ranges:
        events = ranges[0].get("events", [])
        versions = []
        for event in events:
            if "introduced" in event:
                versions.append(f">={event['introduced']}")
            elif "fixed" in event:
                versions.append(f"<{event['fixed']}")
        return ", ".join(versions) if versions else "*"

    versions_list = affected[0].get("versions", [])
    if versions_list:
        return ", ".join(versions_list[:5]) + ("..." if len(versions_list) > 5 else "")

    return "*"


def _get_fixed_version(vuln: dict) -> Optional[str]:
    """Get the fixed version from vulnerability data."""
    affected = vuln.get("affected", [])
    if not affected:
        return None

    for aff in affected:
        for r in aff.get("ranges", []):
            for event in r.get("events", []):
                if "fixed" in event:
                    return event["fixed"]

    return None
