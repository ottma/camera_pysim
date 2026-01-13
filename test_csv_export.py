"""
Test CSV export functionality.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.history import RunHistoryManager
from src.reporting.csv import export_run_to_csv, export_comparison_to_csv, get_csv_string
from src.reporting.clipboard import copy_csv_to_clipboard

# Get all runs
history = RunHistoryManager()
all_runs = history.load_all_runs()

print("=" * 80)
print("Testing CSV Export")
print("=" * 80)

if not all_runs:
    print("No runs found. Run the analysis script first.")
    exit(1)

# Test 1: Export single run
print("\n1. Testing single run export...")
run_id = all_runs[0]['run_id']
print(f"   Exporting run: {run_id}")

try:
    csv_path = export_run_to_csv(run_id)
    print(f"   ✓ CSV exported to: {csv_path}")
    
    # Show first few lines
    with open(csv_path, 'r') as f:
        lines = f.readlines()[:10]
        print(f"\n   First 10 lines:")
        for i, line in enumerate(lines, 1):
            print(f"   {i}: {line.rstrip()[:80]}")
    
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 2: Export comparison (if we have multiple runs)
if len(all_runs) >= 2:
    print("\n2. Testing comparison export...")
    run_ids = [run['run_id'] for run in all_runs[:2]]
    print(f"   Comparing runs: {run_ids}")
    
    try:
        csv_path = export_comparison_to_csv(run_ids)
        print(f"   ✓ Comparison CSV exported to: {csv_path}")
        
        # Show first few lines
        with open(csv_path, 'r') as f:
            lines = f.readlines()[:10]
            print(f"\n   First 10 lines:")
            for i, line in enumerate(lines, 1):
                print(f"   {i}: {line.rstrip()[:80]}")
    
    except Exception as e:
        print(f"   ✗ Error: {e}")
else:
    print("\n2. Skipping comparison export (need at least 2 runs)")

# Test 3: Get CSV as string
print("\n3. Testing CSV string generation...")
try:
    csv_string = get_csv_string(run_id=run_id)
    print(f"   ✓ Generated CSV string ({len(csv_string)} characters)")
    print(f"   First 200 characters:")
    print(f"   {csv_string[:200]}...")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 4: Copy to clipboard
print("\n4. Testing clipboard copy...")
try:
    success = copy_csv_to_clipboard(run_id=run_id)
    if success:
        print("   ✓ Successfully copied to clipboard!")
        print("   You can now paste into Excel (Cmd+V on Mac, Ctrl+V on Windows/Linux)")
    else:
        print("   ✗ Failed to copy to clipboard")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 80)
print("✓ CSV export tests complete!")
print("=" * 80)

