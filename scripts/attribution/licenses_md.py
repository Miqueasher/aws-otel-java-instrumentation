# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
"""Reads licenses/licenses.md, the Gradle license report, into the DEPENDENCY_ATTRIBUTION JSON shape. Stdlib only.

Usage: python3 licenses_md.py <licenses.md>
Prints the JSON list. A package listed under several license headings gets one entry per heading. The report has no
license text, so LicenseText is the license's link.
"""

import json
import re
import sys
from pathlib import Path

ENTRY = re.compile(r"\*\*\d+\*\* \*\*Group:\*\* `([^`]*)` \*\*Name:\*\* `([^`]*)` \*\*Version:\*\* `([^`]*)`")
FIELD = re.compile(r"> - \*\*([^*]+)\*\*: .*?(https?://[^\s)\]\"]+)")


def read(text):
    deps, heading = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
        elif match := ENTRY.match(line):
            group, name, version = match.groups()
            deps.append((f"{group}:{name}", version, heading, {}))
        elif deps and (match := FIELD.match(line)):
            deps[-1][3].setdefault(match[1], match[2])
    return [entry(*d) for d in deps]


def entry(name, version, heading, links):
    url = next((link for field, link in links.items() if field.endswith("Project URL")), "UNKNOWN")
    return {
        "Author": "UNKNOWN",
        "License": "UNKNOWN" if heading == "Unknown" else heading,
        "LicenseText": links.get("POM License") or links.get("Manifest License") or "UNKNOWN",
        "Name": name,
        "NoticeText": "UNKNOWN",
        "URL": url,
        "Version": version,
    }


if __name__ == "__main__":
    deps = read(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not deps:
        print(f"::error::no dependencies found: {sys.argv[1]}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(deps, indent=2))
