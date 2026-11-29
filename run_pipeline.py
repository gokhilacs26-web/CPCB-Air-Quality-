
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

scripts = [
    "src/ingestion.py",
    "src/analyzer.py",
    "src/visualizer.py"
]

print("\n===== CPCB AIR QUALITY PROJECT =====")

for script in scripts:

    print(f"\nRunning {script}...")

    subprocess.run(
        [sys.executable, str(BASE_DIR / script)],
        cwd=BASE_DIR,
        check=True
    )

    print(f"Completed: {script}")

print("\n===== PROJECT COMPLETED SUCCESSFULLY =====")
print("Check the reports folder for graphs and dashboard.")
