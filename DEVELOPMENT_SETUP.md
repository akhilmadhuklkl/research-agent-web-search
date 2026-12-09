# Development Setup

## Python environment

This project uses a local Python virtual environment named `.venv`. The environment keeps this project's packages separate from the packages used by other projects on the computer.

The environment is intentionally excluded from Git through `.gitignore`. It must be recreated on another machine rather than copied from this repository.

## Create the environment

From the project root in PowerShell:

```powershell
python -m venv .venv
```

The project currently has a working environment created with Python 3.14.4. The finalized stack supports Python 3.11 or newer.

## Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

After activation, the terminal prompt should show `(.venv)`.

## Verify the environment

```powershell
python --version
python -c "import sys; print(sys.executable)"
```

The executable path should point to this project's `.venv\Scripts\python.exe`.

## Deactivate

```powershell
deactivate
```

## Install dependencies

After activating the environment, install the declared packages:

```powershell
python -m pip install -r requirements.txt
```

Verify the installation:

```powershell
python -c "import bs4, dotenv, fastapi, openai, pytest, requests; print('Core imports: OK')"
python -m pytest --version
python -m ruff --version
```

The dependency installation is local to `.venv` and does not change the global Python installation.

## Configure local environment variables

Copy the example file and edit the new local file:

```powershell
Copy-Item .env.example .env
```

Put real API keys only in `.env`. The `.gitignore` file excludes `.env`, and application code never prints the secret values. The recommended no-paid-billing setup is a Gemini API key from Google AI Studio plus a Tavily free-tier key. The app uses Gemini's OpenAI-compatible endpoint by default and still supports a compatible alternative through `LLM_BASE_URL`.
