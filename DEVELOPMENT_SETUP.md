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

Dependency installation is handled in the next task.
