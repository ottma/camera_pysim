"""
Comparison reporting functions for camera target analysis.
"""
from ..data.history import RunHistoryManager
from ..data.loaders import load_cameras


def generate_comparison_report(run_ids: list[str], runs_dir: str = "data/runs", config_dir: str = "config"):
    """
    Generate a comparison report showing max detection and classification distances.
    
    Args:
        run_ids: List of run IDs to compare
        runs_dir: Directory containing run JSON files
        config_dir: Directory containing camera YAML config
    """
    history = RunHistoryManager(runs_dir)
    cameras = load_cameras(f"{config_dir}/cameras.yaml")
    
    comparison = history.compare_runs(run_ids)
    
    if 'error' in comparison:
        print(f"Error: {comparison['error']}")
        return
    
    print("\n" + "=" * 120)
    print("CAMERA COMPARISON REPORT - Maximum Detection and Classification Distances")
    print("=" * 120)
    
    # Print run info
    print(f"\nComparing {len(comparison['runs'])} runs:")
    for run in comparison['runs']:
        camera = cameras.get(run['config']['camera_id'])
        camera_name = camera.model if camera else run['config']['camera_id']
        print(f"  - {run['run_id']}: {camera_name} ({run['config']['camera_id']})")
    
    print(f"\nTargets analyzed: {', '.join(comparison['targets'])}")
    print("\n" + "-" * 120)
    
    # Create comparison table
    for target_id in comparison['targets']:
        if target_id not in comparison['comparison_data']:
            continue
        
        target_data = comparison['comparison_data'][target_id]
        
        # Get target name from metadata
        target_name = target_id
        for run in comparison['runs']:
            if target_id in run.get('metadata', {}).get('target_names', {}):
                target_name = run['metadata']['target_names'][target_id]
                break
        
        print(f"\n{target_name} ({target_id}):")
        print("-" * 120)
        print(f"{'Camera':<30} {'Max Detection (m)':<20} {'Max Classification (m)':<25} {'Delta Detection':<20} {'Delta Classification':<20}")
        print("-" * 120)
        
        # Get max distances for each camera
        camera_distances = {}
        for camera_id, data in target_data.items():
            camera = cameras.get(camera_id)
            camera_name = camera.model if camera else camera_id
            camera_distances[camera_id] = {
                'name': camera_name,
                'detection': data.get('max_detection_min'),
                'classification': data.get('max_classification_min')
            }
        
        # Find max values for delta calculation
        max_detection = max([d['detection'] for d in camera_distances.values() if d['detection'] is not None], default=None)
        max_classification = max([d['classification'] for d in camera_distances.values() if d['classification'] is not None], default=None)
        
        # Print rows
        for camera_id, data in camera_distances.items():
            detection_str = f"{data['detection']:.2f}" if data['detection'] is not None else "N/A"
            classification_str = f"{data['classification']:.2f}" if data['classification'] is not None else "N/A"
            
            # Calculate deltas
            if data['detection'] is not None and max_detection is not None:
                delta_detection = data['detection'] - max_detection
                delta_detection_str = f"{delta_detection:+.2f}"
            else:
                delta_detection_str = "N/A"
            
            if data['classification'] is not None and max_classification is not None:
                delta_classification = data['classification'] - max_classification
                delta_classification_str = f"{delta_classification:+.2f}"
            else:
                delta_classification_str = "N/A"
            
            print(f"{data['name']:<30} {detection_str:<20} {classification_str:<25} {delta_detection_str:<20} {delta_classification_str:<20}")
        
        # Highlight best camera
        if max_detection is not None or max_classification is not None:
            best_cameras = []
            if max_detection is not None:
                best_det = [cid for cid, d in camera_distances.items() if d['detection'] == max_detection]
                if best_det:
                    best_cameras.append(f"Detection: {camera_distances[best_det[0]]['name']}")
            if max_classification is not None:
                best_class = [cid for cid, d in camera_distances.items() if d['classification'] == max_classification]
                if best_class:
                    best_cameras.append(f"Classification: {camera_distances[best_class[0]]['name']}")
            
            if best_cameras:
                print(f"\n  Best performing: {', '.join(best_cameras)}")
    
    print("\n" + "=" * 120)

