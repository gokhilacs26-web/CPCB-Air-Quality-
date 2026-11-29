# CPCB-Air-Quality-

Python project for CPCB Air quality data ingestion, auditing, analysis, and visualization.

## Dataset Setup
- Place the raw dataset at `data/raw/city_day.csv` (CSV files are ignored in `.gitignore` to keep the repository lightweight).
- Running ingestion generates `data/processed/clean_cpcb_city_day.csv` and `data/processed/cpcb_ingestion_audit.log`.

## How to Run Ingestion
```powershell
python src/ingestion.py
```
