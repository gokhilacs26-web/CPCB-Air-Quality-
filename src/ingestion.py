"""Defensive CSV ingestion, audit logging, and CityAirQualityAuditor class."""

from pathlib import Path
import csv
from datetime import datetime


POLLUTANT_COLUMNS = ["PM2.5", "PM10", "NO2", "NH3", "SO2", "CO", "O3"]
MISSING_TOKENS = {"", "na", "n/a", "nan", "none", "null"}


def parse_date(raw_date):
    """Return YYYY-MM-DD string if valid, otherwise None."""
    if raw_date is None:
        return None
    text = str(raw_date).strip()
    if not text:
        return None
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d")
        return parsed.strftime("%Y-%m-%d")
    except ValueError:
        return None


def parse_non_negative_number(raw_value):
    """
    Convert raw_value to float.
    - Returns None if blank/missing (allowed so missing values can be handled later).
    - Raises ValueError if text is not a valid number or is negative.
    """
    if raw_value is None:
        return None
    text = str(raw_value).strip()
    if text.lower() in MISSING_TOKENS:
        return None

    value = float(text)  # Raises ValueError if text is non-numeric
    if value < 0:
        raise ValueError(f"Negative value not allowed: {value}")
    return value


class CityAirQualityAuditor:
    """Reads raw CPCB daily data, validates rows, exports clean CSV, and logs issues."""

    def __init__(self, input_path="data/raw/city_day.csv", output_dir="data/processed"):
        self.input_path = Path(input_path)
        self.output_dir = Path(output_dir)
        self.records = []
        self.audit_messages = []
        self.available_cities = set()

    def load_from_csv(self):
        """Read CSV line by line, validate dates and non-negative pollutants, and save outputs."""
        self.records = []
        self.audit_messages = []
        self.available_cities = set()

        try:
            with open(self.input_path, mode="r", newline="", encoding="utf-8") as infile:
                reader = csv.DictReader(infile)
                if not reader.fieldnames:
                    raise ValueError("CSV file has no header row.")

                for row_num, row in enumerate(reader, start=2):
                    city = (row.get("City") or "").strip()
                    clean_date = parse_date(row.get("Date"))

                    if not city:
                        self.audit_messages.append(f"Row {row_num}: Rejected — missing City.")
                        continue

                    if clean_date is None:
                        self.audit_messages.append(
                            f"Row {row_num} ({city}): Rejected — invalid Date '{row.get('Date')}'."
                        )
                        continue

                    cleaned_row = dict(row)
                    cleaned_row["City"] = city
                    cleaned_row["Date"] = clean_date
                    row_valid = True

                    for col in POLLUTANT_COLUMNS:
                        raw_val = row.get(col)
                        try:
                            cleaned_row[col] = parse_non_negative_number(raw_val)
                        except ValueError as exc:
                            self.audit_messages.append(
                                f"Row {row_num} ({city}, {clean_date}): Rejected — {col} ({exc})."
                            )
                            row_valid = False
                            break

                    if row_valid:
                        self.records.append(cleaned_row)
                        self.available_cities.add(city)

        except FileNotFoundError:
            msg = f"FileNotFoundError: Input file not found at '{self.input_path}'."
            self.audit_messages.append(msg)
            raise FileNotFoundError(msg)

        self._check_high_missingness_cities(threshold=0.50)
        self._write_clean_csv()
        self._write_audit_log()
        return self.records

    def _check_high_missingness_cities(self, threshold=0.50):
        """Log cities where more than threshold (default 50%) of tracked pollutant cells are missing."""
        city_total_cells = {}
        city_missing_cells = {}

        for rec in self.records:
            city = rec["City"]
            city_total_cells[city] = city_total_cells.get(city, 0) + len(POLLUTANT_COLUMNS)
            missing_in_row = sum(1 for col in POLLUTANT_COLUMNS if rec.get(col) is None)
            city_missing_cells[city] = city_missing_cells.get(city, 0) + missing_in_row

        for city in sorted(city_total_cells):
            total = city_total_cells[city]
            missing = city_missing_cells.get(city, 0)
            ratio = missing / total if total else 0.0
            if ratio > threshold:
                self.audit_messages.append(
                    f"High Missingness Warning: City '{city}' has {ratio * 100:.1f}% missing "
                    f"pollutant values (> {threshold * 100:.0f}% threshold)."
                )

    def _write_clean_csv(self):
        """Write validated records to data/processed/clean_cpcb_city_day.csv."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        clean_path = self.output_dir / "clean_cpcb_city_day.csv"

        if not self.records:
            with open(clean_path, mode="w", newline="", encoding="utf-8") as outfile:
                writer = csv.writer(outfile)
                writer.writerow(["City", "Date"] + POLLUTANT_COLUMNS)
            return

        fieldnames = list(self.records[0].keys())
        with open(clean_path, mode="w", newline="", encoding="utf-8") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.records)

    def _write_audit_log(self):
        """Write rejected row entries and missing-data warnings to cpcb_ingestion_audit.log."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        log_path = self.output_dir / "cpcb_ingestion_audit.log"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(log_path, mode="w", encoding="utf-8") as logfile:
            logfile.write(f"CPCB Ingestion Audit Log — Generated: {timestamp}\n")
            logfile.write(f"Source File: {self.input_path}\n")
            logfile.write(f"Valid Records Exported: {len(self.records)}\n")
            logfile.write(f"Audit Events Logged: {len(self.audit_messages)}\n")
            logfile.write("-" * 60 + "\n")
            if not self.audit_messages:
                logfile.write("No rejected rows or high-missingness warnings.\n")
            else:
                for entry in self.audit_messages:
                    logfile.write(entry + "\n")

    def _validate_city(self, city):
        """Ensure city is a valid non-empty string present in loaded data."""
        if not isinstance(city, str) or not city.strip():
            raise ValueError("City name must be a non-empty string.")
        target = city.strip()
        if self.available_cities and target not in self.available_cities:
            raise ValueError(f"Unknown or invalid city: '{target}'.")
        return target

    def compute_seasonal_aqi(self, city="Kochi"):
        """Return simple average AQI grouped by season for the given city."""
        target_city = self._validate_city(city)
        season_totals = {}

        for rec in self.records:
            if rec["City"] != target_city:
                continue
            raw_aqi = rec.get("AQI")
            if raw_aqi is None or str(raw_aqi).strip().lower() in MISSING_TOKENS:
                continue
            try:
                aqi_val = float(raw_aqi)
            except ValueError:
                continue
            if aqi_val < 0:
                continue

            month = int(rec["Date"].split("-")[1])
            if month in (6, 7, 8, 9):
                season = "Monsoon"
            elif month in (10, 11):
                season = "Post-Monsoon"
            elif month in (12, 1, 2):
                season = "Winter"
            else:
                season = "Summer"

            season_totals.setdefault(season, []).append(aqi_val)

        return {
            season: round(sum(vals) / len(vals), 2)
            for season, vals in season_totals.items()
            if vals
        }

    def summary_report(self):
        """Return a dictionary summarizing ingested data and audit results."""
        return {
            "input_file": str(self.input_path),
            "valid_rows": len(self.records),
            "cities_found": sorted(self.available_cities),
            "audit_events": len(self.audit_messages),
            "output_dir": str(self.output_dir),
        }


if __name__ == "__main__":
    auditor = CityAirQualityAuditor(input_path="data/raw/city_day.csv")
    auditor.load_from_csv()
    print(auditor.summary_report())