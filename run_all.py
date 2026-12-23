"""Run the analysis in the order described in the README."""

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SCRIPTS = [
    "download_data.py",
    "explore_data.py",
    "build_monthly_dataset.py",
    "plot_data.py",
    "evaluate_linear_models.py",
    "evaluate_neural_networks.py",
    "validate_by_year.py",
    "network_sensitivity.py",
    "evaluate_gaussian_process.py",
    "evaluate_test_models.py",
    "analyse_test_errors.py",
    "plot_credit_gains.py",
    "analyse_stress.py",
    "plot_stress_gains.py",
    "check_ebp_timing.py",
]


def main():
    for step, script in enumerate(SCRIPTS, start=1):
        print(f"\n[{step}/{len(SCRIPTS)}] {script}", flush=True)
        subprocess.run([sys.executable, ROOT / "scripts" / script], cwd=ROOT, check=True)

    print("\nAnalysis complete. See results/ and figures/.")


if __name__ == "__main__":
    main()
