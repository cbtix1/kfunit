#!/usr/bin/env bash
set -Eeuo pipefail

# Install and start KFUnit as an Ubuntu systemd service.
#
# Usage (run as the intended service user, without a leading sudo):
#   cd /path/to/kfunit
#   conda activate 0001                 # or activate a Python virtualenv
#   python -m pip install -e '.[web]'
#   bash deploy/register_service.sh
#
# Requirements: systemd, sudo access, and a Python version accepted by
# pyproject.toml (currently Python 3.13 or newer).
#
# The script asks for sudo only when writing under /etc/systemd/system and when
# calling systemctl. It captures the active Python interpreter so systemd does
# not need to initialize Conda or a virtualenv at boot.
#
# Optional environment variables:
#   KFUNIT_PYTHON=/path/to/python  Select the installed Python environment.
#   KFUNIT_USER=username           Run the service as this Linux user.
#   KFUNIT_SERVICE_NAME=name       Change the unit name (default: kfunit).
#
# Examples:
#   KFUNIT_PYTHON="$PWD/.venv/bin/python" bash deploy/register_service.sh
#   KFUNIT_SERVICE_NAME=kfunit-test bash deploy/register_service.sh
#
# After installation:
#   sudo systemctl status kfunit
#   sudo journalctl -u kfunit -f
#   sudo systemctl restart kfunit
#   sudo systemctl stop kfunit

usage() {
    cat <<'EOF'
Usage: bash deploy/register_service.sh

Installs, enables, and starts the KFUnit systemd service. Run this command as
the intended service user after activating the Python environment in which
kfunit was installed with `python -m pip install -e '.[web]'`.

Environment overrides:
  KFUNIT_PYTHON       Absolute path to the Python interpreter
  KFUNIT_USER         Linux account that will run the service
  KFUNIT_SERVICE_NAME systemd unit name (default: kfunit)

Options:
  -h, --help          Show this help message
EOF
}

case "${1:-}" in
    -h|--help)
        usage
        exit 0
        ;;
    "")
        ;;
    *)
        echo "Unexpected argument: $1" >&2
        usage >&2
        exit 2
        ;;
esac

SERVICE_NAME="${KFUNIT_SERVICE_NAME:-kfunit}"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
DAEMON_PATH="${SCRIPT_DIR}/daemon.sh"

# Restrict the value before using it as a filename under /etc/systemd/system.
if [[ ! "${SERVICE_NAME}" =~ ^[A-Za-z0-9_.@-]+$ ]]; then
    echo "Invalid service name: ${SERVICE_NAME}" >&2
    exit 1
fi

# Prefer the explicitly selected interpreter, then the currently active
# environment. A Conda/virtualenv activation places its Python first in PATH.
if [[ -n "${KFUNIT_PYTHON:-}" ]]; then
    PYTHON_PATH="${KFUNIT_PYTHON}"
elif command -v python >/dev/null 2>&1; then
    PYTHON_PATH="$(command -v python)"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_PATH="$(command -v python3)"
else
    echo "Python was not found. Activate the environment where kfunit is installed first." >&2
    exit 1
fi

PYTHON_DIR="$(cd -- "$(dirname -- "${PYTHON_PATH}")" && pwd -P)"
PYTHON_PATH="${PYTHON_DIR}/$(basename -- "${PYTHON_PATH}")"
if [[ ! -x "${PYTHON_PATH}" ]]; then
    echo "Python is not executable: ${PYTHON_PATH}" >&2
    exit 1
fi

# Fail before installing the unit if the selected environment is incomplete.
if ! "${PYTHON_PATH}" -c "import flask; import kfunit" >/dev/null 2>&1; then
    echo "kfunit and its web dependencies are not installed for ${PYTHON_PATH}." >&2
    echo "Run: ${PYTHON_PATH} -m pip install -e '${PROJECT_ROOT}[web]'" >&2
    exit 1
fi

# When invoked through sudo accidentally, prefer the original login account.
SERVICE_USER="${KFUNIT_USER:-${SUDO_USER:-$(id -un)}}"
if ! id "${SERVICE_USER}" >/dev/null 2>&1; then
    echo "Service user does not exist: ${SERVICE_USER}" >&2
    exit 1
fi
SERVICE_GROUP="$(id -gn "${SERVICE_USER}")"

escape_systemd_value() {
    # Escape characters that systemd treats specially in unit-file values.
    local value="$1"
    value="${value//\\/\\\\}"
    value="${value// /\\x20}"
    value="${value//\"/\\\"}"
    value="${value//%/%%}"
    printf '%s' "${value}"
}

SYSTEMD_PROJECT_ROOT="$(escape_systemd_value "${PROJECT_ROOT}")"
SYSTEMD_DAEMON_PATH="$(escape_systemd_value "${DAEMON_PATH}")"
SYSTEMD_PYTHON_PATH="$(escape_systemd_value "${PYTHON_PATH}")"
SYSTEMD_SERVICE_USER="$(escape_systemd_value "${SERVICE_USER}")"
SYSTEMD_SERVICE_GROUP="$(escape_systemd_value "${SERVICE_GROUP}")"

UNIT_SOURCE="$(mktemp --suffix=.service)"
trap 'rm -f -- "${UNIT_SOURCE}"' EXIT

# Build the unit in a temporary file, then install it atomically as root.
cat >"${UNIT_SOURCE}" <<EOF
[Unit]
Description=KFUnit web service
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
User=${SYSTEMD_SERVICE_USER}
Group=${SYSTEMD_SERVICE_GROUP}
WorkingDirectory=${SYSTEMD_PROJECT_ROOT}
Environment="KFUNIT_PYTHON=${SYSTEMD_PYTHON_PATH}"
Environment="PYTHONUNBUFFERED=1"
ExecStart=/usr/bin/bash "${SYSTEMD_DAEMON_PATH}"
Restart=on-failure
RestartSec=5
TimeoutStopSec=15

[Install]
WantedBy=multi-user.target
EOF

# Ask systemd to validate the generated unit before installing it. This catches
# unsupported directives and malformed paths without replacing the current unit.
if command -v systemd-analyze >/dev/null 2>&1; then
    systemd-analyze verify "${UNIT_SOURCE}"
fi

echo "Installing ${SERVICE_NAME}.service for user ${SERVICE_USER}..."
sudo install -m 0644 "${UNIT_SOURCE}" "/etc/systemd/system/${SERVICE_NAME}.service"

# Reload unit definitions, enable startup at boot, and start the service now.
sudo systemctl daemon-reload
sudo systemctl enable --now "${SERVICE_NAME}.service"
sudo systemctl --no-pager --full status "${SERVICE_NAME}.service"

echo
echo "The service is enabled and will start automatically at boot."
echo "Logs: sudo journalctl -u ${SERVICE_NAME}.service -f"
