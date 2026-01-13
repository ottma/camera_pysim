"""
Intersection finding functions for threshold crossings.
"""
import numpy as np
from ..data.models import Camera
from .projection import project_target_2d


def find_intersection_distance(
    target_width: float,
    target_height: float,
    threshold: float,
    d_min: float,
    d_max: float,
    camera: Camera
) -> tuple[float, float, float] | None:
    """
    Find the distance where pixel_area equals threshold using binary search.
    
    Args:
        target_width: Target width in meters
        target_height: Target height in meters
        threshold: Pixel area threshold
        d_min: Minimum distance to search
        d_max: Maximum distance to search
        camera: Camera object
        
    Returns:
        (distance, pixel_width, pixel_height) or None if not found
    """
    # Binary search for the intersection
    low = max(1.0, d_min * 0.1)  # Start from closer distance
    high = d_max * 1.1
    
    # Check if threshold is achievable
    pw_low, ph_low = project_target_2d(low, target_width, target_height, camera)
    area_low = pw_low * ph_low
    
    pw_high, ph_high = project_target_2d(high, target_width, target_height, camera)
    area_high = pw_high * ph_high
    
    # If threshold is not between low and high, no intersection
    if not (min(area_low, area_high) <= threshold <= max(area_low, area_high)):
        return None
    
    # Binary search
    for _ in range(50):  # Max iterations
        mid = (low + high) / 2.0
        pw_mid, ph_mid = project_target_2d(mid, target_width, target_height, camera)
        area_mid = pw_mid * ph_mid
        
        if abs(area_mid - threshold) < 1e-6:
            return (mid, pw_mid, ph_mid)
        
        if area_mid > threshold:
            low = mid
        else:
            high = mid
    
    # Final check
    pw_final, ph_final = project_target_2d((low + high) / 2.0, target_width, target_height, camera)
    area_final = pw_final * ph_final
    if abs(area_final - threshold) < 1e-3:
        return ((low + high) / 2.0, pw_final, ph_final)
    
    return None


def find_intersections_with_dims(
    distances: np.ndarray,
    pixel_areas: np.ndarray,
    pixel_widths: np.ndarray,
    pixel_heights: np.ndarray,
    threshold: float,
    target_width: float,
    target_height: float,
    camera: Camera
) -> list[tuple[float, float, float]]:
    """
    Find intersection points between pixel_areas curve and threshold line.
    
    Args:
        distances: Array of distances
        pixel_areas: Array of pixel areas
        pixel_widths: Array of pixel widths
        pixel_heights: Array of pixel heights
        threshold: Threshold value
        target_width: Target width in meters
        target_height: Target height in meters
        camera: Camera object
        
    Returns:
        List of (distance, pixel_width, pixel_height) tuples
    """
    intersections = []
    
    # Find where the curve crosses the threshold
    diff = pixel_areas - threshold
    
    # Check if curve starts or ends exactly at threshold
    if abs(diff[0]) < 1e-10:  # Very close to zero
        intersections.append((distances[0], pixel_widths[0], pixel_heights[0]))
    
    if abs(diff[-1]) < 1e-10:  # Very close to zero
        intersections.append((distances[-1], pixel_widths[-1], pixel_heights[-1]))
    
    # If curve starts above threshold and stays above, find intersection at closer distance
    if diff[0] > 0 and diff[-1] > 0:
        # Curve is entirely above threshold - intersection is at closer distance
        result = find_intersection_distance(target_width, target_height, threshold, distances[0] * 0.1, distances[0], camera)
        if result:
            intersections.append(result)
    
    # If curve starts below threshold and stays below, find intersection at farther distance
    if diff[0] < 0 and diff[-1] < 0:
        # Curve is entirely below threshold - intersection is at farther distance
        result = find_intersection_distance(target_width, target_height, threshold, distances[-1], distances[-1] * 2.0, camera)
        if result:
            intersections.append(result)
    
    # Find sign changes (crossings) within the range
    for i in range(len(diff) - 1):
        if diff[i] * diff[i+1] <= 0:  # Sign change indicates crossing
            # Skip if both are exactly zero (already handled above)
            if abs(diff[i]) < 1e-10 and abs(diff[i+1]) < 1e-10:
                continue
            # Linear interpolation to find exact intersection
            if abs(diff[i+1] - diff[i]) > 1e-10:  # Avoid division by zero
                t = -diff[i] / (diff[i+1] - diff[i])
                distance = distances[i] + t * (distances[i+1] - distances[i])
                
                # Interpolate pixel dimensions at intersection point
                pixel_width = pixel_widths[i] + t * (pixel_widths[i+1] - pixel_widths[i])
                pixel_height = pixel_heights[i] + t * (pixel_heights[i+1] - pixel_heights[i])
                
                intersections.append((distance, pixel_width, pixel_height))
    
    # Remove duplicates (in case we added the same point twice)
    unique_intersections = []
    seen_distances = set()
    for dist, w, h in intersections:
        # Round to avoid floating point precision issues
        dist_rounded = round(dist, 2)
        if dist_rounded not in seen_distances:
            seen_distances.add(dist_rounded)
            unique_intersections.append((dist, w, h))
    
    return unique_intersections

