"""
PyPI metadata fetcher - fetch package info from PyPI JSON API.
"""

import json
import time
from typing import Optional
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from urllib.parse import quote

from .models import PackageMetadata, LicenseInfo, LicenseRisk


# SPDX License compatibility matrix
COPILEFT_LICENSES = {
    "GPL-2.0", "GPL-2.0-ONLY", "GPL-2.0-OR-LATER",
    "GPL-3.0", "GPL-3.0-ONLY", "GPL-3.0-OR-LATER",
    "AGPL-3.0", "AGPL-3.0-ONLY", "AGPL-3.0-OR-LATER",
}

PERMISSIVE_LICENSES = {
    "MIT", "BSD-2-CLAUSE", "BSD-3-CLAUSE", "ISC",
    "APACHE-2.0", "0BSD", "X11",
    "PSF-2.0", "PYTHON-2.0",
    "CC0-1.0",
    "ZLIB", "ARTISTIC-2.0",
    "WTFPL",
}

WEAK_COPILEFT = {
    "LGPL-2.0", "LGPL-2.1", "LGPL-3.0",
    "MPL-2.0", "MPL-2.0-NO-COPYLEFT-EXCEPTION",
    "CDDL-1.0", "CDDL-1.1",
    "EPL-1.0", "EPL-2.0",
    "EUPL-1.1", "EUPL-1.2",
}


def classify_license(spdx_id: str) -> LicenseInfo:
    """Classify a license by its SPDX identifier."""
    if not spdx_id or spdx_id in ("UNKNOWN", "Other"):
        return LicenseInfo(spdx_id=spdx_id or "UNKNOWN", risk=LicenseRisk.UNKNOWN)

    upper = spdx_id.upper()

    if upper in PERMISSIVE_LICENSES:
        return LicenseInfo(
            spdx_id=spdx_id,
            name=_license_name(spdx_id),
            risk=LicenseRisk.SAFE,
            is_copyleft=False,
        )

    if upper in WEAK_COPILEFT:
        return LicenseInfo(
            spdx_id=spdx_id,
            name=_license_name(spdx_id),
            risk=LicenseRisk.CAUTION,
            is_copyleft=True,
        )

    if upper in COPILEFT_LICENSES:
        return LicenseInfo(
            spdx_id=spdx_id,
            name=_license_name(spdx_id),
            risk=LicenseRisk.RISKY,
            is_copyleft=True,
        )

    return LicenseInfo(
        spdx_id=spdx_id,
        name=_license_name(spdx_id),
        risk=LicenseRisk.UNKNOWN,
        is_copyleft=False,
    )


def _license_name(spdx_id: str) -> str:
    """Get human-readable license name."""
    names = {
        "MIT": "MIT License",
        "Apache-2.0": "Apache License 2.0",
        "GPL-3.0": "GNU General Public License v3.0",
        "GPL-3.0-only": "GNU General Public License v3.0 (only)",
        "GPL-3.0-or-later": "GNU General Public License v3.0 or later",
        "AGPL-3.0": "GNU Affero General Public License v3.0",
        "BSD-2-Clause": "BSD 2-Clause License",
        "BSD-3-Clause": "BSD 3-Clause License",
        "ISC": "ISC License",
        "LGPL-3.0": "GNU Lesser General Public License v3.0",
        "MPL-2.0": "Mozilla Public License 2.0",
        "Unlicense": "The Unlicense",
        "CC0-1.0": "Creative Commons Zero v1.0 Universal",
        "PSF-2.0": "Python Software Foundation License 2.0",
    }
    return names.get(spdx_id, spdx_id)


class PyPIClient:
    """Client for fetching package metadata from PyPI."""

    BASE_URL = "https://pypi.org/pypi"
    REQUEST_TIMEOUT = 15
    CACHE: dict[str, dict] = {}
    RATE_LIMIT_DELAY = 0.1  # 100ms between requests

    def __init__(self, cache_enabled: bool = True):
        self.cache_enabled = cache_enabled
        self._last_request_time = 0

    def _rate_limit(self):
        """Simple rate limiting."""
        now = time.time()
        elapsed = now - self._last_request_time
        if elapsed < self.RATE_LIMIT_DELAY:
            time.sleep(self.RATE_LIMIT_DELAY - elapsed)
        self._last_request_time = time.time()

    def _request(self, url: str) -> Optional[dict]:
        """Make an HTTP request with error handling."""
        self._rate_limit()
        try:
            req = Request(url, headers={
                "Accept": "application/json",
                "User-Agent": "dep-scope/1.0.0 (https://github.com/gitstq/dep-scope)",
            })
            with urlopen(req, timeout=self.REQUEST_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (URLError, HTTPError, json.JSONDecodeError, OSError):
            return None

    def get_package_info(self, name: str) -> Optional[PackageMetadata]:
        """Fetch package metadata from PyPI."""
        normalized = name.lower().replace("-", "-").replace("_", "-")

        if self.cache_enabled and normalized in self.CACHE:
            return self._parse_pypi_response(normalized, self.CACHE[normalized])

        url = f"{self.BASE_URL}/{quote(normalized, safe='')}/json"
        data = self._request(url)

        if data is None:
            return None

        if self.cache_enabled:
            self.CACHE[normalized] = data

        return self._parse_pypi_response(normalized, data)

    def _parse_pypi_response(self, name: str, data: dict) -> PackageMetadata:
        """Parse PyPI JSON response into PackageMetadata."""
        info = data.get("info", {})
        releases = data.get("releases", {})

        # Determine latest version
        latest_version = info.get("version", "")

        # Get last upload date
        last_upload = ""
        if latest_version and latest_version in releases:
            files = releases[latest_version]
            if files:
                last_upload = files[0].get("upload_time_iso_8601", "")

        # Extract license
        license_str = info.get("license", "") or ""
        classifiers = info.get("classifiers", [])

        # Try to get SPDX from classifiers if license field is empty
        spdx_id = self._extract_spdx_from_classifiers(classifiers)
        if not spdx_id and license_str:
            spdx_id = self._normalize_license_string(license_str)

        license_info = classify_license(spdx_id)

        # Check for deprecation
        is_deprecated = any(
            "Development Status :: 7" in c for c in classifiers
        )

        # Check for archived
        is_archived = info.get("classifiers", []) and any(
            "Status :: Deprecated" in c for c in classifiers
        )

        # Extract dependencies
        requires_dist = info.get("requires_dist", []) or []

        return PackageMetadata(
            name=name,
            version=latest_version,
            summary=info.get("summary", "") or "",
            license=license_info,
            author=info.get("author", "") or "",
            last_upload=last_upload,
            project_urls=info.get("project_urls", {}) or {},
            python_requires=info.get("requires_python", "") or "",
            classifiers=classifiers,
            dependencies=[str(r) for r in requires_dist],
            is_archived=is_archived,
            is_deprecated=is_deprecated,
        )

    def _extract_spdx_from_classifiers(self, classifiers: list[str]) -> str:
        """Extract SPDX license ID from Trove classifiers."""
        for c in classifiers:
            if c.startswith("License :: "):
                # Try to map classifier to SPDX
                parts = c.split(" :: ")
                if len(parts) >= 2:
                    license_name = parts[-1].strip()
                    return self._classifier_to_spdx(license_name)
        return ""

    def _classifier_to_spdx(self, name: str) -> str:
        """Map Trove classifier license name to SPDX ID."""
        mapping = {
            "MIT License": "MIT",
            "BSD License": "BSD-3-Clause",
            "ISC License (ISCL)": "ISC",
            "GNU General Public License (GPL)": "GPL-3.0-or-later",
            "GNU General Public License v3 (GPLv3)": "GPL-3.0-or-later",
            "GNU General Public License v3 or later (GPLv3+)": "GPL-3.0-or-later",
            "GNU Lesser General Public License v3 (LGPLv3)": "LGPL-3.0",
            "GNU Affero General Public License v3": "AGPL-3.0",
            "Apache Software License": "Apache-2.0",
            "Apache Software License 2.0": "Apache-2.0",
            "Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0",
            "Public Domain": "CC0-1.0",
            "Python Software Foundation License": "PSF-2.0",
            "OSI Approved :: GNU General Public License v2 (GPLv2)": "GPL-2.0",
            "OSI Approved :: GNU General Public License v3 (GPLv3)": "GPL-3.0-or-later",
            "OSI Approved :: MIT License": "MIT",
            "OSI Approved :: Apache Software License": "Apache-2.0",
            "OSI Approved :: BSD License": "BSD-3-Clause",
            "OSI Approved :: ISC License (ISCL)": "ISC",
        }
        return mapping.get(name, name)

    def _normalize_license_string(self, license_str: str) -> str:
        """Normalize a raw license string to SPDX ID."""
        s = license_str.strip().upper()
        simple_map = {
            "MIT": "MIT",
            "APACHE 2.0": "Apache-2.0",
            "APACHE-2.0": "Apache-2.0",
            "BSD": "BSD-3-Clause",
            "BSD 3-CLAUSE": "BSD-3-Clause",
            "BSD 2-CLAUSE": "BSD-2-Clause",
            "GPLV3": "GPL-3.0-or-later",
            "GPL V3": "GPL-3.0-or-later",
            "GPL-3.0": "GPL-3.0-or-later",
            "ISC": "ISC",
            "MPL-2.0": "MPL-2.0",
        }
        return simple_map.get(s, license_str.strip())
