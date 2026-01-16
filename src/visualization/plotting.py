"""
Visualization functions for camera target analysis.
"""
import matplotlib.pyplot as plt
from ..data.models import Target, Camera
import numpy as np


def plot_target_analysis(
    target: Target,
    camera: Camera,
    distances: np.ndarray,
    pixel_areas_min: np.ndarray,
    pixel_areas_max: np.ndarray,
    classification_threshold: float,
    detection_threshold: float,
    save_fig: bool = True
):
    """
    Plot pixel area curves for a target.
    
    Args:
        target: Target object
        camera: Camera object
        distances: Array of distances
        pixel_areas_min: Array of pixel areas for min curve
        pixel_areas_max: Array of pixel areas for max curve
        classification_threshold: Classification threshold
        detection_threshold: Detection threshold
        save_fig: Whether to save the figure
    """
    plt.figure()
    plt.plot(distances, pixel_areas_min, color="blue", label="Min")
    plt.plot(distances, pixel_areas_max, color="magenta", label="Max")
    plt.xlabel("Distance [m]")
    plt.ylabel("Pixel area [px²]")
    plt.title(f"{target.name} ({target.nato_class}) - {camera.model} camera")
    plt.axhline(y=classification_threshold, color='#862633', linestyle='--', linewidth=1, label='Classification')
    plt.axhline(y=detection_threshold, color='red', linestyle='--', linewidth=1, label='Detection')
    plt.xlim([distances[0], distances[-1]])
    plt.ylim(0)
    plt.grid(True)
    plt.legend()
    
    if save_fig:
        figure_name = f"{target.name.replace(' ', '_')}_{target.nato_class}_{camera.type}_fov{camera.fov_horizontal_deg}.png"
        plt.savefig(figure_name, dpi=150, bbox_inches='tight')
        print(f"Saved: {figure_name}")
    
    plt.show()

