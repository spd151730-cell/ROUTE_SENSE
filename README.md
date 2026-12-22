# Route Sense — Task 1

This folder contains the Task 1 synthetic delivery dataset and a small validation script.

## Project structure

```text
ROUTE_SENSE/
├── data/
│   └── route_sense_deliveries.csv
├── notebooks/
├── src/
├── check_dataset.py
├── requirements.txt
└── README.md
```

## Open in VS Code

1. Extract the `ROUTE_SENSE.zip` file.
2. In VS Code, select **File → Open Folder** and choose the extracted `ROUTE_SENSE` folder.
3. Open **Terminal → New Terminal**.

## Windows setup (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python check_dataset.py
```

If PowerShell blocks activation, run the script using the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe check_dataset.py
```

## Dataset notes

- The CSV is the file supplied for this project.
- The records are synthetic, not real delivery observations.
- Missing actual durations for unfinished and cancelled deliveries are expected. Do not replace them with zero.
- The first ETA should be calculated from information available at pickup.
