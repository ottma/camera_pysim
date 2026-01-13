"""
Test script for history management functionality.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.history import RunHistoryManager

# Initialize history manager
history = RunHistoryManager()

print("=" * 80)
print("Testing History Management")
print("=" * 80)

# Test 1: Load all runs
print("\n1. Loading all runs...")
all_runs = history.load_all_runs()
print(f"   Found {len(all_runs)} runs")
if all_runs:
    print(f"   Latest run: {all_runs[0]['run_id']}")
    print(f"   Camera: {all_runs[0]['config']['camera_id']}")
    print(f"   Targets: {all_runs[0]['config']['target_ids']}")
    print(f"   Timestamp: {all_runs[0]['timestamp']}")

# Test 2: Load specific run
if all_runs:
    print("\n2. Loading specific run...")
    run_id = all_runs[0]['run_id']
    run = history.load_run_by_id(run_id)
    if run:
        print(f"   ✓ Successfully loaded run: {run_id}")
        print(f"   Camera: {run['config']['camera_id']}")
        print(f"   Detection threshold: {run['config']['detection_threshold_px2']}px²")
        print(f"   Classification threshold: {run['config']['classification_threshold_px2']}px²")
        
        # Show results for first target
        if run['results']:
            first_target = list(run['results'].keys())[0]
            target_results = run['results'][first_target]
            print(f"\n   Results for {first_target}:")
            print(f"     Detection intersections (min): {len(target_results['min']['detection'])}")
            print(f"     Classification intersections (min): {len(target_results['min']['classification'])}")
            if target_results['min']['detection']:
                point = target_results['min']['detection'][0]
                print(f"     Example detection point: {point['distance_m']:.2f}m, {point['width_px']:.2f}px x {point['height_px']:.2f}px")

# Test 3: Filter by camera
print("\n3. Filtering runs by camera...")
if all_runs:
    camera_id = all_runs[0]['config']['camera_id']
    camera_runs = history.get_runs_by_camera(camera_id)
    print(f"   Found {len(camera_runs)} runs for camera '{camera_id}'")

# Test 4: Filter by target
print("\n4. Filtering runs by target...")
if all_runs:
    target_id = all_runs[0]['config']['target_ids'][0]
    target_runs = history.get_runs_by_target(target_id)
    print(f"   Found {len(target_runs)} runs with target '{target_id}'")

# Test 5: Compare runs (if we have multiple)
print("\n5. Testing run comparison...")
if len(all_runs) >= 2:
    run_ids = [run['run_id'] for run in all_runs[:2]]
    comparison = history.compare_runs(run_ids)
    print(f"   Comparing {len(run_ids)} runs...")
    print(f"   Cameras: {comparison['cameras']}")
    print(f"   Targets: {comparison['targets']}")
    
    if comparison['comparison_data']:
        first_target = list(comparison['comparison_data'].keys())[0]
        print(f"\n   Comparison data for {first_target}:")
        for camera_id, data in comparison['comparison_data'][first_target].items():
            print(f"     {camera_id}:")
            print(f"       Max detection (min): {data['max_detection_min']:.2f}m" if data['max_detection_min'] else "       Max detection (min): None")
            print(f"       Max classification (min): {data['max_classification_min']:.2f}m" if data['max_classification_min'] else "       Max classification (min): None")
elif len(all_runs) == 1:
    print("   Only 1 run found. Need at least 2 runs for comparison.")
    print("   Run the analysis script again with a different camera to create more runs.")
else:
    print("   No runs found. Run the analysis script first.")

print("\n" + "=" * 80)
print("✓ History management tests complete!")
print("=" * 80)

