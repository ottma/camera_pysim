"""
CSV export functions for camera target analysis.
Excel-friendly tab-separated and comma-separated formats.
"""
import csv
from pathlib import Path
from typing import List, Dict, Optional
from ..data.models import Camera
from ..data.history import RunHistoryManager


def export_run_to_csv(
    run_id: str,
    output_path: Optional[str] = None,
    runs_dir: str = "data/runs",
    config_dir: str = "config",
    delimiter: str = "\t"  # Tab-separated for Excel
) -> str:
    """
    Export a single run to CSV format.
    
    Args:
        run_id: Run ID to export
        output_path: Output file path (if None, generates from run_id)
        runs_dir: Directory containing run JSON files
        config_dir: Directory containing camera YAML config
        delimiter: CSV delimiter (default: tab for Excel)
        
    Returns:
        Path to exported CSV file
    """
    from ..data.loaders import load_cameras
    
    history = RunHistoryManager(runs_dir)
    cameras = load_cameras(f"{config_dir}/cameras.yaml")
    
    run = history.load_run_by_id(run_id)
    if not run:
        raise ValueError(f"Run '{run_id}' not found")
    
    camera = cameras.get(run['config']['camera_id'])
    camera_name = camera.model if camera else run['config']['camera_id']
    
    # Generate output path if not provided
    if output_path is None:
        output_path = f"data/runs/{run_id}_export.csv"
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=delimiter)
        
        # Header information
        writer.writerow([f"Camera: {camera_name} ({run['config']['camera_id']})"])
        writer.writerow([f"Detection Threshold: {run['config']['detection_threshold_px2']} px²"])
        writer.writerow([f"Classification Threshold: {run['config']['classification_threshold_px2']} px²"])
        writer.writerow([f"Run Date: {run['timestamp']}"])
        writer.writerow([])  # Empty row
        
        # Table header
        writer.writerow([
            "Target",
            "NATO Class",
            "Curve",
            "Threshold",
            "Distance (m)",
            "Width (px)",
            "Height (px)",
            "Area (px²)",
            "Bounding Box"
        ])
        
        # Data rows
        for target_id, target_results in run['results'].items():
            # Get target name and NATO class from metadata
            target_name = run.get('metadata', {}).get('target_names', {}).get(target_id, target_id)
            nato_class = run.get('metadata', {}).get('target_nato_classes', {}).get(target_id, '')
            
            for curve_type in ['min', 'max']:
                if curve_type in target_results:
                    for threshold_type in ['detection', 'classification']:
                        if threshold_type in target_results[curve_type]:
                            for point in target_results[curve_type][threshold_type]:
                                bbox = f"{point['width_px']:.2f} x {point['height_px']:.2f}"
                                writer.writerow([
                                    target_name,
                                    nato_class,
                                    curve_type,
                                    threshold_type,
                                    f"{point['distance_m']:.2f}",
                                    f"{point['width_px']:.2f}",
                                    f"{point['height_px']:.2f}",
                                    f"{point['area_px2']:.2f}",
                                    bbox
                                ])
    
    return str(output_file)


def export_comparison_to_csv(
    run_ids: List[str],
    output_path: Optional[str] = None,
    runs_dir: str = "data/runs",
    config_dir: str = "config",
    delimiter: str = "\t"  # Tab-separated for Excel
) -> str:
    """
    Export comparison of multiple runs to CSV format.
    Focuses on maximum detection and classification distances.
    
    Args:
        run_ids: List of run IDs to compare
        output_path: Output file path (if None, generates from run_ids)
        runs_dir: Directory containing run JSON files
        config_dir: Directory containing camera YAML config
        delimiter: CSV delimiter (default: tab for Excel)
        
    Returns:
        Path to exported CSV file
    """
    from ..data.loaders import load_cameras
    
    history = RunHistoryManager(runs_dir)
    cameras = load_cameras(f"{config_dir}/cameras.yaml")
    
    comparison = history.compare_runs(run_ids)
    
    if 'error' in comparison:
        raise ValueError(comparison['error'])
    
    # Generate output path if not provided
    if output_path is None:
        run_ids_str = "_".join([rid.replace(":", "-") for rid in run_ids[:2]])
        output_path = f"data/runs/comparison_{run_ids_str}.csv"
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=delimiter)
        
        # Header information
        writer.writerow(["Comparison Report: Maximum Detection and Classification Distances"])
        writer.writerow([f"Date Range: {comparison['runs'][-1]['timestamp']} to {comparison['runs'][0]['timestamp']}"])
        writer.writerow([])
        
        # Camera information
        writer.writerow(["Cameras compared:"])
        for run in comparison['runs']:
            camera = cameras.get(run['config']['camera_id'])
            camera_name = camera.model if camera else run['config']['camera_id']
            writer.writerow([f"  - {run['run_id']}: {camera_name} ({run['config']['camera_id']})"])
        writer.writerow([])
        
        # Table header
        writer.writerow([
            "Target",
            "NATO Class",
            "Camera",
            "Max Detection Distance (m) - Min",
            "Max Detection Distance (m) - Max",
            "Max Classification Distance (m) - Min",
            "Max Classification Distance (m) - Max"
        ])
        
        # Data rows
        for target_id in comparison['targets']:
            if target_id not in comparison['comparison_data']:
                continue
            
            target_data = comparison['comparison_data'][target_id]
            
            # Get target name from metadata
            target_name = target_id
            nato_class = ''
            for run in comparison['runs']:
                if target_id in run.get('metadata', {}).get('target_names', {}):
                    target_name = run['metadata']['target_names'][target_id]
                if target_id in run.get('metadata', {}).get('target_nato_classes', {}):
                    nato_class = run['metadata']['target_nato_classes'][target_id]
                if target_name != target_id and nato_class:
                    break
            
            for camera_id, data in target_data.items():
                camera = cameras.get(camera_id)
                camera_name = camera.model if camera else camera_id
                
                detection_min = f"{data['max_detection_min']:.2f}" if data['max_detection_min'] is not None else "N/A"
                detection_max = f"{data['max_detection_max']:.2f}" if data['max_detection_max'] is not None else "N/A"
                classification_min = f"{data['max_classification_min']:.2f}" if data['max_classification_min'] is not None else "N/A"
                classification_max = f"{data['max_classification_max']:.2f}" if data['max_classification_max'] is not None else "N/A"
                
                writer.writerow([
                    target_name,
                    nato_class,
                    camera_name,
                    detection_min,
                    detection_max,
                    classification_min,
                    classification_max
                ])
    
    return str(output_file)


def get_csv_string(
    run_id: Optional[str] = None,
    run_ids: Optional[List[str]] = None,
    runs_dir: str = "data/runs",
    config_dir: str = "config",
    delimiter: str = "\t"
) -> str:
    """
    Get CSV content as string (for copy-to-clipboard).
    
    Args:
        run_id: Single run ID to export
        run_ids: List of run IDs to compare (if run_id not provided)
        runs_dir: Directory containing run JSON files
        config_dir: Directory containing camera YAML config
        delimiter: CSV delimiter
        
    Returns:
        CSV content as string
    """
    import io
    
    if run_id:
        output_path = export_run_to_csv(run_id, None, runs_dir, config_dir, delimiter)
    elif run_ids:
        output_path = export_comparison_to_csv(run_ids, None, runs_dir, config_dir, delimiter)
    else:
        raise ValueError("Either run_id or run_ids must be provided")
    
    # Read the file and return as string
    with open(output_path, 'r', encoding='utf-8') as f:
        return f.read()

