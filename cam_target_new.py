"""
Refactored camera target analysis script using YAML configuration.
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

from src.data.loaders import load_targets, load_cameras
from src.data.history import RunHistoryManager
from src.core.projection import calculate_pixel_metrics
from src.core.intersections import find_intersections_with_dims
from src.visualization.plotting import plot_target_analysis
from src.reporting.console import generate_console_report


def run_analysis(
    camera_id: str,
    target_ids: list[str],
    detection_threshold: float,
    classification_threshold: float,
    num_points: int = 1000,
    save_fig: bool = True,
    config_dir: str = "config"
):
    """
    Run camera target analysis.
    
    Args:
        camera_id: ID of camera to use
        target_ids: List of target IDs to analyze
        detection_threshold: Detection threshold in px²
        classification_threshold: Classification threshold in px²
        num_points: Number of distance points to calculate
        save_fig: Whether to save plots
        config_dir: Directory containing YAML config files
    """
    # Load configurations
    targets = load_targets(f"{config_dir}/targets.yaml")
    cameras = load_cameras(f"{config_dir}/cameras.yaml")
    
    # Get camera
    camera = cameras.get(camera_id)
    if not camera:
        raise ValueError(f"Camera '{camera_id}' not found")
    
    # Store all intersections for report
    all_intersections = {}
    
    # Default distance range (can be overridden per target if needed)
    default_d_min = 200
    default_d_max = 15000
    
    for target_id in target_ids:
        target = targets.get(target_id)
        if not target:
            print(f"Warning: Target '{target_id}' not found, skipping")
            continue
        
        # Use default distance range (can be made configurable per target)
        d_min = default_d_min
        d_max = default_d_max
        
        distances = np.linspace(d_min, d_max, num_points)
        
        # Calculate pixel metrics using target dimensions
        # For now, use same dimensions for both min and max curves
        pixel_widths, pixel_heights, pixel_areas = calculate_pixel_metrics(
            distances, target.width_m, target.height_m, camera
        )
        
        # Find intersections for detection threshold
        intersections_detection = find_intersections_with_dims(
            distances, pixel_areas, pixel_widths, pixel_heights,
            detection_threshold, target.width_m, target.height_m, camera
        )
        
        # Find intersections for classification threshold
        intersections_classification = find_intersections_with_dims(
            distances, pixel_areas, pixel_widths, pixel_heights,
            classification_threshold, target.width_m, target.height_m, camera
        )
        
        # Store intersections (using 'min' key for compatibility with report format)
        all_intersections[target_id] = {
            'min': {
                'detection': intersections_detection,
                'classification': intersections_classification
            },
            'max': {
                'detection': [],  # Empty for now since we use single dimensions
                'classification': []
            },
            'target_name': target.name,
            'target_nato_class': target.nato_class
        }
        
        # Plot curves
        plot_target_analysis(
            target, camera, distances, pixel_areas, pixel_areas,  # Same for min/max
            detection_threshold, classification_threshold, save_fig
        )
    
    # Generate report
    generate_console_report(all_intersections, camera)
    
    # Save run to history
    history_manager = RunHistoryManager()
    run_id = history_manager.save_run_result(
        camera_id=camera_id,
        target_ids=target_ids,
        detection_threshold=detection_threshold,
        classification_threshold=classification_threshold,
        intersections=all_intersections,
        num_points=num_points
    )
    print(f"\nRun saved with ID: {run_id}")
    
    # Export to CSV
    from src.reporting.csv import export_run_to_csv
    try:
        csv_path = export_run_to_csv(run_id)
        print(f"CSV exported to: {csv_path}")
    except Exception as e:
        print(f"Warning: Could not export CSV: {e}")
    
    return all_intersections, run_id


if __name__ == "__main__":
    # Configuration
    save_fig = True
    camera_id = "thermal_default"  # or "eo_default"
    target_ids = ["small_puma", "mini_inspire", "micro_mini3"]
    
    detection_threshold = 60
    classification_threshold = 400
    num_points = 1000
    
    # Run analysis
    run_analysis(
        camera_id=camera_id,
        target_ids=target_ids,
        detection_threshold=detection_threshold,
        classification_threshold=classification_threshold,
        num_points=num_points,
        save_fig=save_fig
    )

