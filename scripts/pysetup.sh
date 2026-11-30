#!/usr/bin/env bash
# pysetup.sh - put the Python virtual environment in the workspace.
# Usage:  bash -i scripts/pysetup.sh py_env
#
# FAST PATH: the ready-made image (see .devcontainer/Dockerfile) already holds
# a complete environment at /opt/py_env. We just point ./py_env at it - nothing
# is downloaded and it takes about a second.
#
# If requirements.txt in the repo is newer than the one the image was built
# from, the missing or changed packages are installed on top (one time, a few
# minutes). Rebuilding the image makes that go away - see
# .devcontainer/IMAGE-MAINTENANCE.md.
#
# FALLBACK: no ready-made environment (the plain base image, a local Docker
# setup, or a fork), so create the environment and install everything from
# requirements.txt. Slower, but always works.

PYTHON_ENV=${1:-py_env}
PREBUILT_ENV=${PREBUILT_ENV:-/opt/py_env}

if [ -f "./requirements.txt" ]; then
  REQ="./requirements.txt"
elif [ -f "./requirements/requirements.txt" ]; then
  REQ="./requirements/requirements.txt"
else
  REQ="/workspaces/ai-aip/requirements/requirements.txt"
fi

# Use the ready-made environment when the image has one - unless this workspace
# already has its own real py_env folder (a codespace created before the image
# existed), which is left alone.
if [ -x "$PREBUILT_ENV/bin/python" ] && { [ ! -e "./$PYTHON_ENV" ] || [ -L "./$PYTHON_ENV" ]; }; then
  ln -sfn "$PREBUILT_ENV" "./$PYTHON_ENV"
  if cmp -s "$REQ" "$PREBUILT_ENV/requirements.baked.txt"; then
    echo "[pysetup] Using the ready-made Python environment from the image - nothing to download."
  else
    echo "[pysetup] requirements.txt has changed since the image was built."
    echo "[pysetup] Updating the Python packages to match (one time, a few minutes)..."
    "$PREBUILT_ENV/bin/pip" install -r "$REQ" \
      && cp "$REQ" "$PREBUILT_ENV/requirements.baked.txt"
  fi
else
  python3 -m venv "./$PYTHON_ENV"
  source "./$PYTHON_ENV/bin/activate"
  pip3 install -r "$REQ"
fi

# Activate the environment in every new terminal (added once, not twice).
grep -qxF "source $(pwd)/$PYTHON_ENV/bin/activate" ~/.bashrc 2>/dev/null \
  || echo "source $(pwd)/$PYTHON_ENV/bin/activate" >> ~/.bashrc
