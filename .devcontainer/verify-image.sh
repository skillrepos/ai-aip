#!/usr/bin/env bash
# Checks that the ready-made image really contains what the labs need.
#
# The build workflow runs this inside the freshly built image BEFORE it is
# published, so an image that fails any check never reaches students.
# You can also run it yourself in a codespace:
#     bash .devcontainer/verify-image.sh
#
# Optional argument: the requirements file to compare the image against
# (default: requirements/requirements.txt in the current folder).

REQ="${1:-requirements/requirements.txt}"
PY=/opt/py_env/bin/python
fail=0
ok()  { echo "OK    $1"; }
bad() { echo "FAIL  $1"; fail=1; }

# 1. The Python environment exists and the codespace user can change it.
if [ -x "$PY" ]; then ok "Python environment is at /opt/py_env"; else bad "no Python environment at /opt/py_env"; fi
if [ -w /opt/py_env ]; then ok "/opt/py_env is writable by $(whoami)"; else bad "/opt/py_env is not writable by $(whoami)"; fi

# 2. It was built from the same requirements.txt the repo has now.
if [ -f "$REQ" ]; then
  if cmp -s "$REQ" /opt/py_env/requirements.baked.txt; then
    ok "image matches $REQ"
  else
    bad "image was built from a different requirements.txt than $REQ - rebuild the image"
  fi
else
  echo "SKIP  no $REQ here to compare against"
fi

# 3. Every library the labs import loads, and PyTorch is the CPU-only build.
if "$PY" - <<'PYEOF'
import torch, langchain_ollama, crewai, smolagents, autogen, fix_busted_json
import fastmcp, chromadb, pdfplumber, openai, sentence_transformers, pytest
assert torch.__version__.endswith("+cpu"), f"expected the CPU-only torch, got {torch.__version__}"
from importlib.metadata import version
print(f"      torch {torch.__version__} | fastmcp {version('fastmcp')} | crewai {version('crewai')}")
PYEOF
then ok "lab libraries import"; else bad "a lab library failed to import"; fi

if /opt/py_env/bin/pip list 2>/dev/null | grep -q -i -E '^(nvidia-|triton)'; then
  bad "GPU packages are installed (they add ~5 GB and are never used)"
else
  ok "no GPU packages"
fi

# 4. The embedding model for Lab 4 is already downloaded (checked with the
#    network switched off for this one command).
if HF_HUB_OFFLINE=1 "$PY" -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')" >/dev/null 2>&1; then
  ok "embedding model all-MiniLM-L6-v2 is in the image"
else
  bad "embedding model all-MiniLM-L6-v2 is not in the image"
fi

# 5. Ollama is installed and both model names the labs use are present.
if command -v ollama >/dev/null 2>&1; then
  ok "ollama is installed"
  started=""
  if ! curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
    ollama serve >/tmp/verify-ollama.log 2>&1 &
    started=$!
    for _ in $(seq 1 60); do
      curl -sf http://127.0.0.1:11434/api/tags >/dev/null 2>&1 && break
      sleep 1
    done
  fi
  models="$(ollama list 2>/dev/null)"
  for m in llama3.2:3b llama3.2:latest; do
    if echo "$models" | grep -q "^$m"; then ok "model $m is in the image"; else bad "model $m is missing"; fi
  done
  if [ -n "$started" ]; then kill "$started" 2>/dev/null; wait "$started" 2>/dev/null; fi
else
  bad "ollama is not installed"
fi

echo
if [ "$fail" -eq 0 ]; then echo "IMAGE OK"; else echo "IMAGE HAS PROBLEMS - see FAIL lines above"; fi
exit "$fail"
