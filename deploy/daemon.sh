#!/usr/bin/env bash
set -Eeuo pipefail

# KFUnit service process launcher.
#
# This script is normally started by kfunit.service, not directly. It must keep
# Python in the foreground so systemd can monitor, stop, and restart it.
#
# Manual usage:
#   bash deploy/daemon.sh
#   KFUNIT_PYTHON=/absolute/path/to/python bash deploy/daemon.sh
#
# KFUNIT_PYTHON must point to an environment where kfunit and its web
# dependencies are installed. If omitted, python3 from PATH is used.

# Resolve paths relative to this file so the project can be checked out in any
# directory. The working directory is also useful for an editable installation.
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
PYTHON_BIN="${KFUNIT_PYTHON:-python3}"

cd "${PROJECT_ROOT}"

# Do not append '&' here: systemd is responsible for background execution.
# exec also ensures that systemd signals are delivered directly to Python.
exec "${PYTHON_BIN}" -m kfunit.web.main
