# Local Environment Setup (No containers)
**Not guaranteed to work on all systems/setups - the recommended environment is a GitHub Codespace, as described in [README.md](README.md).**

This guide explains how to run the **Implementing AI Agents in Python** labs without GitHub Codespaces or Docker. It installs on your own machine the same pieces the Codespace has: a Python environment named `py_env`, Ollama with the `llama3.2` model, and VS Code with the course's Merge Info extension.

---

## 1) Check that this guide fits your machine

| Your machine | Use this guide? |
|---|---|
| Mac with Apple silicon (M1/M2/M3/M4...), macOS 14 (Sonoma) or later | **Yes** - this is the best local option for these Macs |
| Linux, 64-bit (x86_64 or arm64) | **Yes** |
| Windows | **Yes, inside WSL 2** (Ubuntu) - follow the Linux steps in a WSL terminal. |
| Windows where WSL and Docker are blocked (for example a locked-down work laptop) | Use the **backup route in section 15** (Git Bash, untested). |
| Intel Mac | **No** - the PyTorch version the course uses has no Intel Mac build. Use [Local_Setup_Mac_Docker_Desktop.md](Local_Setup_Mac_Docker_Desktop.md). |
| Apple silicon Mac on macOS 13 or older | **No** - same reason. Use the Docker guide (slower) or a Codespace. |

You also need at least 16 GB RAM (the Codespace has 16 GB) and about 10 GB of free disk space.

---

## 2) Prerequisites

Install the following:

- **Python 3.11** - the version the Codespace uses. 3.12 and 3.13 also meet the course's package requirements; **3.10 and older and 3.14 do not.**
  - macOS: from https://www.python.org/downloads/ or `brew install python@3.11`
  - Ubuntu / WSL: `sudo apt install python3.11 python3.11-venv` if `python3 --version` shows something older than 3.11
- **Git**
- **Ollama** (local model runtime):
  - macOS: https://ollama.com/download (the app starts the Ollama server for you)
  - Linux / WSL: `curl -fsSL https://ollama.com/install.sh | sh`
- **VS Code** with the `code` command on your PATH - the labs use `code` and `code -d` to open files and the diff/merge views.
  - macOS: in VS Code press `Cmd+Shift+P` and run *Shell Command: Install 'code' command in PATH*
  - Windows / WSL: install VS Code on Windows plus its **WSL** extension; `code` then works from the WSL terminal

---

## 3) Clone the repository

```bash
git clone https://github.com/skillrepos/ai-aip.git
cd ai-aip
```

(On Windows, do this in the WSL terminal, inside your Linux home folder - not under `/mnt/c/...`.)

---

## 4) Create and activate the Python environment

The Codespace's environment is called `py_env`; use the same name:

```bash
python3.11 -m venv py_env
source py_env/bin/activate
python --version     # should say 3.11 (or 3.12 / 3.13)
```

(If you installed 3.12 or 3.13, use `python3.12` or `python3.13` in the first command.)

**Activate it in every new terminal** (`source py_env/bin/activate`) - the Codespace does this for you, a local setup does not. In VS Code, also pick it as the interpreter: `Cmd/Ctrl+Shift+P` → *Python: Select Interpreter* → `./py_env/bin/python`.

---

## 5) Install the Python packages

```bash
pip install --upgrade pip wheel
pip install -r requirements/requirements.txt
```

This takes several minutes and about 2 GB. On Linux it installs the CPU-only build of PyTorch, like the Codespace; on a Mac it installs the normal Mac build.

---

## 6) Start Ollama and pull the model

On macOS the Ollama app runs the server. On Linux / WSL, start it in the background:

```bash
ollama serve > /tmp/ollama-serve.log 2>&1 &
```

Confirm it is listening (default `127.0.0.1:11434`) - you should see JSON output:
```bash
curl http://127.0.0.1:11434/api/tags
```

Pull the model the labs use. `llama3.2` and `llama3.2:3b` are two names for the same ~2 GB model and the labs use both; the second pull finishes instantly:

```bash
ollama pull llama3.2
ollama pull llama3.2:3b
ollama list
```

---

## 7) Install the course's VS Code extensions

From the repository folder:

```bash
code --install-extension .devcontainer/merge-info-0.3.1.vsix
code --install-extension mathematic.vscode-pdf
```

Merge Info shows the hover notes and yellow highlights used during the diff/merge steps. The PDF viewer lets you open `data/offices.pdf` in Lab 4.

---

## 8) Set up your Groq key (needed for Labs 3 and 4)

Create a free Groq API key as shown in **step 4 of [README.md](README.md)**. Then:

- **Linux / WSL** (bash):
  ```bash
  source scripts/setup-key.sh
  ```
- **macOS** (the Terminal uses zsh, and `setup-key.sh` is written for bash) - set the two variables yourself, and add the same two lines to `~/.zshrc` so new terminals get them:
  ```bash
  export AGENT_PROVIDER=groq
  export GROQ_API_KEY=your-key-here
  ```

Then check it (any system):
```bash
bash scripts/check-groq.sh
```
You should see `OK` for Lab 3 and Lab 4.

---

## 9) Run the warm-up script

With `py_env` active:

```bash
python scripts/warmup.py --embed --keep-alive 300m --auto-pull &
```

Wait for **READY FOR WORKSHOP!**, then press `Enter`. Besides loading the model, this downloads the small embedding model Lab 4 uses, so that download doesn't happen in the middle of the lab.

---

## 10) Run the labs

Open the lab guide and follow it:

```bash
code labs.md
```

Run the lab commands in the VS Code terminal, from the folders the labs say (most start with `cd agents`), with `py_env` active and Ollama running.

---

## 11) Troubleshooting

**`No matching distribution found for torch==2.15.0`**
Your Python is older than 3.11, or you are on an Intel Mac. Check `python --version`; on an Intel Mac use the Docker guide instead.

**`uvloop` fails to install**
You are installing on plain Windows with `requirements.txt`. Use a WSL terminal (see section 1), or follow section 15, which uses `requirements/requirements-windows.txt`.

**`ollama: command not found`**
Reinstall Ollama or ensure it is on your PATH. Start the server (section 6) before running any lab that uses the local model.

**Model not found**
Run `ollama pull llama3.2` and `ollama pull llama3.2:3b`, and make sure the Ollama server is running.

**`code: command not found`**
See the VS Code item in section 2.

**Wrong Python environment / `ModuleNotFoundError`**
Run `source py_env/bin/activate` in that terminal. In VS Code, select the `py_env` interpreter.

**Port already in use**
The labs need port 11434 (Ollama) and port 8000 (Lab 2's MCP server). On macOS/Linux, `lsof -i :8000` shows what is using a port; stop that program and try again.

---

## 12) How this compares to the Codespace

The Codespace does all of this for you: it creates `py_env` from `requirements/requirements.txt`, starts Ollama with `llama3.2` already present, installs the Merge Info and PDF extensions, and activates `py_env` in every terminal. The steps above repeat that locally: **create `py_env` → install packages → start Ollama → pull the model → install extensions → set the Groq key → warm up → run the labs**.

---

## 13) Clean up

To remove the environment and the model later:

```bash
deactivate 2>/dev/null || true
rm -rf py_env

# Remove the model (optional)
ollama rm llama3.2:3b llama3.2
```

---

## 14) Quick Start (macOS Apple silicon / Linux / WSL)

```bash
# Clone
git clone https://github.com/skillrepos/ai-aip.git
cd ai-aip

# Python environment (Python 3.11-3.13)
python3.11 -m venv py_env && source py_env/bin/activate
pip install --upgrade pip wheel
pip install -r requirements/requirements.txt

# Ollama (macOS: just make sure the Ollama app is running)
ollama serve > /tmp/ollama-serve.log 2>&1 &    # Linux / WSL
ollama pull llama3.2 && ollama pull llama3.2:3b

# VS Code extensions
code --install-extension .devcontainer/merge-info-0.3.1.vsix
code --install-extension mathematic.vscode-pdf

# Groq key (see section 8), then:
bash scripts/check-groq.sh

# Warm up, then open labs.md and follow the steps
python scripts/warmup.py --embed --keep-alive 300m --auto-pull &
code labs.md
```

---

## 15) Backup: plain Windows with Git Bash (untested)

> **Use this only if you can't use a Codespace, Docker or WSL** - for example on a locked-down work laptop. It has not been tested end to end. If something fails, a Codespace (see [README.md](README.md)) is the quickest way to get going.

Two things differ from the steps above:
- The package list is **`requirements/requirements-windows.txt`** - the same as `requirements.txt` minus `uvloop`, which doesn't install on Windows (nothing in the labs needs it).
- The labs and scripts use bash commands (`source`, `cp`, `curl ... &`), so you work in **Git Bash** - not PowerShell or Command Prompt.

**a) Install**
- **Python 3.11** from https://www.python.org/downloads/windows/ (64-bit installer; tick *Add python.exe to PATH*). 3.12 or 3.13 also work.
- **Git for Windows** from https://git-scm.com/download/win - this includes Git Bash.
- **Ollama for Windows** from https://ollama.com/download - it runs in the background (tray icon) once installed.
- **VS Code** from https://code.visualstudio.com/ (tick *Add to PATH*).

**b) Make Git Bash VS Code's terminal**
Open VS Code, press `Ctrl+Shift+P`, run *Terminal: Select Default Profile*, and choose **Git Bash**. Run every lab command in this VS Code terminal. (The separate Git Bash window can hang when a lab program waits for you to type something; the VS Code terminal doesn't.)

**c) Clone and create the environment** - in the VS Code Git Bash terminal:
```bash
git clone https://github.com/skillrepos/ai-aip.git
cd ai-aip
code .                                  # reopen VS Code in the repo folder

py -3.11 -m venv py_env
source py_env/Scripts/activate          # note: Scripts, not bin
python --version                        # should say 3.11 (or 3.12 / 3.13)

# Avoid character-encoding errors from the labs' symbols, now and in new terminals
export PYTHONUTF8=1
echo 'export PYTHONUTF8=1' >> ~/.bashrc
```
Activate the environment in every new terminal with `source py_env/Scripts/activate`, and select `py_env\Scripts\python.exe` as VS Code's interpreter (*Python: Select Interpreter*).

**d) Install the packages**
```bash
pip install --upgrade pip wheel
pip install -r requirements/requirements-windows.txt
```

**e) Pull the model** (the Ollama app is already running the server):
```bash
ollama pull llama3.2
ollama pull llama3.2:3b
ollama list
```

**f) Then continue with sections 7-10 above** (VS Code extensions, Groq key using `source scripts/setup-key.sh`, warm-up, labs). If `bash scripts/check-groq.sh` later says the key is MISSING in a new terminal, run `source scripts/setup-key.sh` again in that terminal.
