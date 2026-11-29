# Graph Modular Engine
Modular graph visualization platform with plugin architecture and Django web interface

## Team

- Tara Bogdanić (SV 33/2024)
- Staša Stamenković (SV 50/2024)
- Ignjatije Ignjatović (SV 19/2024)

## Requirements

- Python 3.10 or newer (tested with Python 3.15.0)
- Git

## Setup

Run these commands from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ./api -e ./platform -e ./test_plugins/stub_source -e ./test_plugins/stub_visualizer
```

## Running tests

From the repository root, with the virtual environment activated:

```powershell
python -m unittest discover -s api/tests -v
python -m unittest discover -s platform/tests -v
```