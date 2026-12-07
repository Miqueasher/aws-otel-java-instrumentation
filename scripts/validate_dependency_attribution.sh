#!/bin/bash
# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0
set -e -o pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
REPO_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"
REPORT_FILE="$REPO_ROOT/licenses/licenses.md"
# Shown in messages relative to the repository root, the same on every machine.
REPORT_NAME=licenses/licenses.md

usage() {
    echo "Usage: $0 <license-config.yml>"
    echo "Example: $0 .github/allowed-licenses.yml"
    exit 1
}

if [ $# -ne 1 ]; then
    usage
fi

CONFIG_FILE="$1"

if [ ! -f "$CONFIG_FILE" ]; then
    echo "Error: Config file not found: $CONFIG_FILE"
    exit 1
fi

if [ ! -f "$REPORT_FILE" ]; then
    echo "Error: License report not found: $REPORT_NAME"
    exit 1
fi

echo "Validating dependency licenses..."

# Checks every license heading in the report against the allow list. Unknown licenses are warnings here.
if python3 "$SCRIPT_DIR/attribution/licenses_md.py" "$REPORT_FILE" |
    python3 "$SCRIPT_DIR/attribution/check_licenses.py" --warn-unknown "$CONFIG_FILE" /dev/stdin; then
    echo "✅ All dependency licenses are valid and allowed"
    exit 0
else
    echo "See 'If the check fails' in attribution/README.md for what to do."
    exit 1
fi
