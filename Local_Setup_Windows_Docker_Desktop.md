# Local Setup Guide for Windows (Docker Desktop)

**The recommended environment is a GitHub Codespace, as described in [README.md](README.md).** This guide runs the same dev container on your Windows machine instead.

## Prerequisites

### System Requirements
- Windows 10 64-bit (version 2004 or higher) or Windows 11, on an Intel/AMD (x64) processor
- At least 4 CPU cores
- 16 GB RAM (the Codespace has 16 GB)
- 32 GB free disk space
- WSL 2 (Windows Subsystem for Linux 2)

### Required Software

#### 1. Enable WSL 2
Open PowerShell as Administrator and run:
```powershell
wsl --install
```

After installation completes, restart your computer. WSL 2 with Ubuntu will be installed by default.

To verify WSL 2 is installed:
```powershell
wsl --list --verbose
```

#### 2. Install Docker Desktop
- Download from: https://www.docker.com/products/docker-desktop
- Run the installer
- During installation, ensure "Use WSL 2 instead of Hyper-V" is selected
- Restart your computer after installation
- Launch Docker Desktop and complete the setup
- Ensure Docker Desktop is running (you'll see the whale icon in your system tray)

**Important**: In Docker Desktop settings:
- Go to Settings → General
- Ensure "Use the WSL 2 based engine" is checked
- Go to Settings → Resources → WSL Integration
- Enable integration with your Ubuntu distribution

#### 3. Install Visual Studio Code
- Download from: https://code.visualstudio.com/
- Run the installer
- During installation, select:
  - "Add to PATH"
  - "Register Code as an editor for supported file types"
- Launch VS Code

#### 4. Install Dev Containers Extension
- Open VS Code
- Press `Ctrl+Shift+X` to open Extensions
- Search for "Dev Containers" (published by Microsoft)
- Click **Install**

#### 5. Install WSL Extension (Recommended)
- In VS Code Extensions
- Search for "WSL" (published by Microsoft)
- Click **Install**

## Setup Steps

### 1. Clone the Repository
Cloning inside WSL is recommended (it is faster - see *Performance Tips* below):
```bash
wsl
git clone https://github.com/skillrepos/ai-aip.git
cd ai-aip
```

Or, from PowerShell or Windows Terminal:
```powershell
git clone https://github.com/skillrepos/ai-aip.git
cd ai-aip
```

### 2. Open in VS Code
From the repository directory:
```bash
code .
```

### 3. Reopen in Container
When VS Code opens, you should see a notification asking if you want to "Reopen in Container":
- Click **Reopen in Container**

If you don't see the notification:
- Press `Ctrl+Shift+P` to open the Command Palette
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

### WSL 2 Not Installed or Wrong Version
Check your WSL version:
```powershell
wsl --list --verbose
```

If you see version 1, upgrade to version 2:
```powershell
wsl --set-version Ubuntu 2
```

### Docker Desktop Not Running
If you see "Docker is not running" errors:
- Check that Docker Desktop is running (whale icon in system tray)
- Ensure WSL 2 integration is enabled in Docker Desktop settings
- Try restarting Docker Desktop
- Restart the WSL 2 service:
  ```powershell
  wsl --shutdown
  ```
  Then restart Docker Desktop

### Container Fails to Start
- Ensure you have enough disk space (32 GB free)
- Check Docker Desktop has enough resources: Settings → Resources (at least 4 CPUs and 8 GB memory)
- Ensure your antivirus isn't blocking Docker

### "Cannot connect to Docker daemon" Error
- Verify Docker Desktop is running
- In Docker Desktop, go to Settings → Resources → WSL Integration
- Ensure your Ubuntu distribution is enabled
- Run in PowerShell:
  ```powershell
  wsl --shutdown
  ```
  Then restart Docker Desktop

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
Lab 2's MCP server listens on port 8000 inside the container, and Ollama on port 11434. Both stay inside the container; if VS Code forwards them and the same port is busy on your machine, it picks another local port by itself. No action needed.

### File Permission Issues
If you encounter permission errors, ensure your repository is cloned in a location accessible to WSL:
- Recommended: Clone inside WSL (e.g., `/home/username/ai-aip`)
- Avoid: Windows filesystem paths like `C:\Users\...`

## Performance Tips

For better performance:
1. Clone repositories inside the WSL filesystem (not Windows filesystem)
2. Allocate more resources to Docker in Settings → Resources
3. Close unnecessary applications to free up RAM

## Next Steps

Once setup is complete, you're ready to start the workshop! Refer to [labs.md](labs.md) for the lab instructions.

## Stopping the Container

When you're done working:
- Close VS Code or
- Press `Ctrl+Shift+P` and select "Dev Containers: Reopen Folder Locally"

Docker Desktop can continue running in the background or be quit from the system tray icon.

## Additional Resources

- [Docker Desktop WSL 2 Backend](https://docs.docker.com/desktop/windows/wsl/)
- [Developing in WSL with VS Code](https://code.visualstudio.com/docs/remote/wsl)
- [Dev Containers Documentation](https://code.visualstudio.com/docs/devcontainers/containers)
