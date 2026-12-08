# Local Setup Guide for Mac (Docker Desktop)

**The recommended environment is a GitHub Codespace, as described in [README.md](README.md).** This guide runs the same dev container on your Mac instead.

> **Which Mac do you have?** (Apple menu → *About This Mac*)
> - **Intel Mac:** use this guide.
> - **Apple silicon Mac (M1/M2/M3/M4...):** use [Local_Setup_No_Docker.md](Local_Setup_No_Docker.md) instead if you are on macOS 14 (Sonoma) or later. The course's ready-made container image is built for Intel/AMD processors, so on Apple silicon Docker Desktop has to emulate it, and the local model answers very slowly. If you must use Docker on Apple silicon, turn on *Use Rosetta for x86_64/amd64 emulation on Apple Silicon* in Docker Desktop → Settings → General, and expect the local-model labs to be slow.

## Prerequisites

### System Requirements
- macOS (Intel - see the note above)
- At least 4 CPU cores
- 16 GB RAM (the Codespace has 16 GB)
- 32 GB free disk space

### Required Software

#### 1. Install Docker Desktop
- Download from: https://www.docker.com/products/docker-desktop
- Choose **Mac with Intel chip** (or *Mac with Apple chip* if you are following the Apple silicon note above)
- Install by dragging Docker.app to Applications
- Launch Docker Desktop and complete the setup
- Ensure Docker Desktop is running (you'll see the whale icon in your menu bar)
- In Docker Desktop → Settings → Resources, give it at least 4 CPUs and 8 GB of memory (more is better)

#### 2. Install Visual Studio Code
- Download from: https://code.visualstudio.com/
- Open the downloaded .zip file
- Drag Visual Studio Code to your Applications folder
- Launch VS Code

#### 3. Install Dev Containers Extension
- Open VS Code
- Press `Cmd+Shift+X` to open Extensions
- Search for "Dev Containers" (published by Microsoft)
- Click **Install**

## Setup Steps

### 1. Clone the Repository
Open Terminal and run:
```bash
git clone https://github.com/skillrepos/ai-aip.git
cd ai-aip
```

### 2. Open in VS Code
```bash
code .
```
(If `code` is not found, open VS Code, press `Cmd+Shift+P`, and run *Shell Command: Install 'code' command in PATH*.)

### 3. Reopen in Container
When VS Code opens, you should see a notification asking if you want to "Reopen in Container":
- Click **Reopen in Container**

If you don't see the notification:
- Press `Cmd+Shift+P` to open the Command Palette
- Type "Dev Containers: Reopen in Container"
- Press Enter

### 4. Wait for the first start
The first time, Docker downloads the course's ready-made image (`ghcr.io/skillrepos/ai-aip-devcontainer`). It is several GB, because the Python environment, Ollama and the `llama3.2` model are already inside it, so how long this takes depends mostly on your internet connection. After the download, the setup scripts find everything in place and finish in seconds. Later starts skip the download.

You can monitor progress in the VS Code terminal.

### 5. Check that Ollama and the model are there
Ollama starts automatically with the container. To verify:
```bash
ollama list
```
You should see `llama3.2:3b` and `llama3.2:latest` (two names for the same model).

If Ollama is not running, start it manually:
```bash
ollama serve &
```

### 6. Set up your Groq key (needed for Labs 3 and 4)
Follow **steps 4 and 5 in [README.md](README.md)**: create a free Groq API key, then in the container terminal run:
```bash
source scripts/setup-key.sh
bash scripts/check-groq.sh
```
You should see `OK` for Lab 3 and Lab 4.

### 7. Run the warm-up script
```bash
python scripts/warmup.py --embed --keep-alive 300m --auto-pull &
```
Wait for **READY FOR WORKSHOP!**, then press `Enter` to get back to a prompt.

### 8. Open the labs
Open `labs.md` and follow along.

## Troubleshooting

### Docker Desktop Not Running
If you see "Docker is not running" errors:
- Check that Docker Desktop is running (whale icon in menu bar)
- Try restarting Docker Desktop
- Ensure you've completed the Docker Desktop setup wizard

### Container Fails to Start
- Ensure you have enough disk space (32 GB free)
- Check Docker Desktop has enough resources: Docker Desktop → Settings → Resources (at least 4 CPUs and 8 GB memory)

### Model Missing
If `ollama list` does not show `llama3.2`, run the setup script, which pulls whatever is missing:
```bash
bash scripts/startOllama.sh
```

### Hover notes / yellow highlights missing during merges
The Merge Info extension installs itself when VS Code attaches to the container. If its notes don't appear, run this in the container terminal and reload the window:
```bash
code --install-extension .devcontainer/merge-info-0.3.1.vsix --force
```

### Ports
Lab 2's MCP server listens on port 8000 inside the container, and Ollama on port 11434. Both stay inside the container; if VS Code forwards them and the same port is busy on your Mac, it picks another local port by itself. No action needed.

## Next Steps

Once setup is complete, you're ready to start the workshop! Refer to [labs.md](labs.md) for the lab instructions.

## Stopping the Container

When you're done working:
- Close VS Code or
- Press `Cmd+Shift+P` and select "Dev Containers: Reopen Folder Locally"

Docker Desktop can continue running in the background or be quit from the menu bar icon.
