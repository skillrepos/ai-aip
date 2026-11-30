# Ready-made dev container image for "Implementing AI Agents in Python".
#
# Everything in here used to be downloaded and installed in front of the
# student each time a codespace was created. Building it into an image once
# means a new codespace starts with it all already in place.
#
# What is inside:
#   - Python 3 and a complete virtual environment at /opt/py_env, installed
#     from requirements/requirements.txt
#   - the embedding model Lab 4 uses (all-MiniLM-L6-v2)
#   - Ollama, plus the llama3.2 model the labs run on
#   - Node LTS (the old setup had it too)
#
# REBUILD THIS IMAGE whenever requirements/requirements.txt or this file
# changes. See IMAGE-MAINTENANCE.md in this folder for how (short version:
# pushing either file to main rebuilds it automatically).

FROM mcr.microsoft.com/devcontainers/base:bookworm

# Links the published image to this repo on GitHub.
LABEL org.opencontainers.image.source="https://github.com/skillrepos/ai-aip"
LABEL org.opencontainers.image.description="Ready-made Codespaces image for the Implementing AI Agents in Python workshop"

# ---------------------------------------------------------------------------
# 1. System packages
#    zstd is required by the Ollama installer. build-essential and python3-dev
#    are there so a Python package that has to compile something still installs.
# ---------------------------------------------------------------------------
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        zstd curl ca-certificates \
        python3 python3-venv python3-pip python3-dev build-essential && \
    rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------------
# 2. Node LTS
# ---------------------------------------------------------------------------
RUN curl -fsSL https://deb.nodesource.com/setup_lts.x | bash - && \
    apt-get install -y --no-install-recommends nodejs && \
    rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------------
# 3. Ollama, without the GPU add-ons
#    Codespaces have no GPU. Removing the GPU files in the SAME step is what
#    keeps them out of the image.
# ---------------------------------------------------------------------------
RUN curl -fsSL https://ollama.com/install.sh | sh && \
    rm -rf /usr/local/lib/ollama/cuda_v12 \
           /usr/local/lib/ollama/cuda_v13 \
           /usr/local/lib/ollama/mlx_cuda_v13 \
           /usr/local/lib/ollama/vulkan && \
    ollama --version

# ---------------------------------------------------------------------------
# 4. Folders owned by the codespace user
#    The Python environment and the model store are created BY the "vscode"
#    user (the user a codespace runs as), so students can add packages or pull
#    another model without sudo. Doing it this way, rather than a chown
#    afterwards, avoids storing a second copy of ~4 GB in the image.
# ---------------------------------------------------------------------------
RUN install -d -o vscode -g vscode /opt/py_env /opt/ollama-models

# Ollama keeps its models here instead of the home folder.
ENV OLLAMA_MODELS=/opt/ollama-models

COPY --chown=vscode:vscode requirements/requirements.txt /tmp/requirements.txt

USER vscode

# ---------------------------------------------------------------------------
# 5. The Python environment
#    requirements.txt already asks for the CPU-only build of PyTorch, so no
#    GPU libraries are downloaded. The checks at the end make the build FAIL
#    if the environment is not usable - a broken image is never published.
#    A copy of requirements.txt is kept next to the environment so that
#    scripts/pysetup.sh can tell when the image has fallen behind the repo.
#    (Keep comments out of the RUN body below.)
# ---------------------------------------------------------------------------
RUN set -eux; \
    python3 -m venv /opt/py_env; \
    /opt/py_env/bin/pip install --no-cache-dir --upgrade pip; \
    /opt/py_env/bin/pip install --no-cache-dir -r /tmp/requirements.txt; \
    cp /tmp/requirements.txt /opt/py_env/requirements.baked.txt; \
    /opt/py_env/bin/python -c "import torch, langchain_ollama, crewai, smolagents, autogen, fix_busted_json, fastmcp, chromadb, pdfplumber, openai, sentence_transformers, pytest; assert torch.__version__.endswith('+cpu'), torch.__version__; print('python environment OK - torch', torch.__version__, '| fastmcp', fastmcp.__version__)"; \
    if /opt/py_env/bin/pip list 2>/dev/null | grep -i -E '^(nvidia-|triton)'; then echo 'GPU packages were installed - they should not be'; exit 1; fi

# ---------------------------------------------------------------------------
# 6. The embedding model for Lab 4
#    Downloaded as the codespace user so it lands where the labs look for it.
# ---------------------------------------------------------------------------
RUN /opt/py_env/bin/python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2').encode(['ready']); print('embedding model OK')"

# ---------------------------------------------------------------------------
# 7. The local model
#    About 2 GB that every student would otherwise download at startup.
#    "llama3.2" and "llama3.2:3b" are two names for the same model, and the
#    labs use both, so both names are registered (the second costs nothing).
#    A model can only be pulled while the Ollama server is running, so the
#    server is started and stopped inside this one step.
# ---------------------------------------------------------------------------
RUN set -eu; \
    ollama serve > /tmp/build-ollama.log 2>&1 & \
    OLLAMA_PID=$!; \
    for i in $(seq 1 60); do \
        if curl -sf http://127.0.0.1:11434/api/tags > /dev/null 2>&1; then break; fi; \
        sleep 1; \
    done; \
    ollama pull llama3.2:3b; \
    ollama pull llama3.2; \
    ollama list; \
    kill "$OLLAMA_PID" 2>/dev/null || true; \
    wait "$OLLAMA_PID" 2>/dev/null || true; \
    rm -f /tmp/build-ollama.log

# Hand back to the default user, the same as the base image.
USER root
