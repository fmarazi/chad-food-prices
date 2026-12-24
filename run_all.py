"""Run the three steps in order: python run_all.py"""
import subprocess
import sys

for step in ("01_controle_prix.py", "02_prevision.py", "03_calendrier_et_marches.py"):
    print(f"\n=== {step}", flush=True)
    subprocess.run([sys.executable, step], check=True)
