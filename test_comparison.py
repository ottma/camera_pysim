"""
Test comparison reporting.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.history import RunHistoryManager
from src.reporting.comparison import generate_comparison_report

# Get all runs
history = RunHistoryManager()
all_runs = history.load_all_runs()

if len(all_runs) >= 2:
    print(f"Found {len(all_runs)} runs. Comparing latest 2...")
    run_ids = [run['run_id'] for run in all_runs[:2]]
    generate_comparison_report(run_ids)
else:
    print(f"Found {len(all_runs)} runs. Need at least 2 runs for comparison.")
    print("Run the analysis script with different cameras to create more runs.")

