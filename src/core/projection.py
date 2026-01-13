"""
Core projection calculations for camera target analysis.
"""
import math
from ..data.models import Camera


def project_target_2d(
    distance_m: float,
    target_width_m: float,
    target_height_m: float,
    camera: Camera
) -> tuple[float, float]:
    """
    Computes the projected target width and height in pixels for a 2D image
    using a pinhole camera model and exact trig (no small-angle approximation).
    
    Args:
        distance_m: Distance to target in meters
        target_width_m: Target width in meters
        target_height_m: Target height in meters
        camera: Camera object with sensor and FOV specifications
        
    Returns:
        Tuple of (pixel_width, pixel_height)
    """
    if distance_m <= 0:
        raise ValueError("distance_m must be > 0")

    # Convert FOVs to radians
    h_fov_rad = math.radians(camera.fov_horizontal_deg)
    v_fov_rad = math.radians(camera.fov_vertical_deg)

    # Angular width and height of the target:
    # theta = 2 * atan( (size/2) / distance )
    theta_w = 2 * math.atan((target_width_m / 2.0) / distance_m)
    theta_h = 2 * math.atan((target_height_m / 2.0) / distance_m)

    # Fractions of the horizontal and vertical FOV
    frac_w = theta_w / h_fov_rad
    frac_h = theta_h / v_fov_rad

    # Pixel projection
    pixel_width = frac_w * camera.sensor_width_px
    pixel_height = frac_h * camera.sensor_height_px

    # Clamp to valid sensor range
    pixel_width = max(0.0, min(pixel_width, float(camera.sensor_width_px)))
    pixel_height = max(0.0, min(pixel_height, float(camera.sensor_height_px)))

    return pixel_width, pixel_height


def calculate_pixel_metrics(
    distances: list[float],
    target_width_m: float,
    target_height_m: float,
    camera: Camera
) -> tuple:
    """
    Calculate pixel widths, heights, and areas for a target at various distances.
    
    Args:
        distances: List of distances in meters
        target_width_m: Target width in meters
        target_height_m: Target height in meters
        camera: Camera object
        
    Returns:
        Tuple of (pixel_widths, pixel_heights, pixel_areas) as numpy arrays
    """
    import numpy as np
    
    pixel_widths = []
    pixel_heights = []
    pixel_areas = []
    
    for d in distances:
        pw, ph = project_target_2d(d, target_width_m, target_height_m, camera)
        pixel_widths.append(pw)
        pixel_heights.append(ph)
        pixel_areas.append(pw * ph)  # approximate pixel footprint (bounding box)

    return np.array(pixel_widths), np.array(pixel_heights), np.array(pixel_areas)

