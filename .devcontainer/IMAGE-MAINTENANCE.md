# The ready-made Codespaces image

New codespaces for this course can start from a ready-made image instead of
installing everything in front of the student.

```
ghcr.io/skillrepos/ai-aip-devcontainer:latest
```

## What is in the image

| Piece | Notes |
|---|---|
| Python 3 and the full virtual environment at `/opt/py_env` | Installed from `requirements/requirements.txt` (CPU-only PyTorch) |
| Embedding model `all-MiniLM-L6-v2` | Lab 4 |
| Ollama | GPU add-ons removed |
| Local model `llama3.2` / `llama3.2:3b` | Two names, one ~2 GB model; stored in `/opt/ollama-models` |
| Node LTS | Same as the old setup |

At codespace startup, `scripts/pysetup.sh` points `py_env` at `/opt/py_env`
and `scripts/startOllama.sh` sees Ollama and the model are already there.
Neither downloads anything.

## How to update the image

**Rebuild it whenever one of these changes:**

- `requirements/requirements.txt`
- `.devcontainer/Dockerfile`

**The usual way - it happens by itself.** Commit and push the change to
`main`. The *Build devcontainer image* workflow
(`.github/workflows/build-devcontainer.yml`) starts on its own, builds the
image, checks it, and publishes it. Watch it on the repo's **Actions** tab.
Expect something like 10-15 minutes. A green tick means new codespaces get the
new image.

**To rebuild without changing a file** (for example to pick up a newer Ollama):
Actions tab -> *Build devcontainer image* -> **Run workflow**.

**By hand from the Mac** (only if Actions is unavailable; needs Docker Desktop).
Run from the top folder of the repo:

```bash
docker login ghcr.io -u YOUR_GITHUB_USERNAME
docker build --platform linux/amd64 -f .devcontainer/Dockerfile -t ghcr.io/skillrepos/ai-aip-devcontainer:latest .
docker push ghcr.io/skillrepos/ai-aip-devcontainer:latest
```

`--platform linux/amd64` is required: Codespaces run on amd64, and a Mac with
Apple silicon builds arm64 unless told otherwise.

These do **not** need a rebuild: `devcontainer.json`, anything in `scripts/`,
the labs, the agent code, images, docs.

## What if I forget to rebuild?

Nothing breaks. The image keeps a copy of the `requirements.txt` it was built
from. If the repo's copy is different, `pysetup.sh` installs the difference
when the codespace is created and says so in the terminal. Students wait a few
extra minutes until the image is rebuilt.

## One-time setup (first build only)

1. After the first green workflow run, open
   `github.com/orgs/skillrepos/packages/container/ai-aip-devcontainer/settings`.
2. Under **Danger Zone**, change visibility to **Public**, so every student's
   codespace can download it. (Same as the other course images.)

If the first run fails at the publish step with `denied`, open the same
settings page -> **Manage Actions access** -> add the `ai-aip` repository with
**Write**.

## Checking an image

The workflow runs `.devcontainer/verify-image.sh` inside the new image before
publishing. If a check fails the run goes red and the old image stays in
place.

To check from inside a codespace:

```bash
bash .devcontainer/verify-image.sh
```

Every line should say `OK`, ending with `IMAGE OK`.

## Going back to an earlier image

Every build is also published with its date, for example
`ghcr.io/skillrepos/ai-aip-devcontainer:2026-11-30`. To go back, change the
`"image"` line in the devcontainer file to that dated name and push.

## How codespaces get the image

There is one codespace configuration, `.devcontainer/devcontainer.json`. Its
`"image"` line names the ready-made image, so every new codespace downloads it
automatically. Students do nothing different.

The image has to exist and be public **before** that line points at it. If the
line names an image that cannot be downloaded, new codespaces fail to start
properly. That is why the very first build is done before the switch.

## Local Docker and forks

- The image is built for amd64 (what Codespaces use). On a Mac with Apple
  silicon running the labs in Docker Desktop, it would run under emulation,
  which is slow. Local users are better off with the plain base image, where
  the scripts fall back to installing everything.
- A fork can use the image as long as the package is public.
