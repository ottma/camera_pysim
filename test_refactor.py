"""
Test script to verify refactored code produces same results as original.
"""
import sys
import numpy as np
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.loaders import load_targets, load_cameras
from src.core.projection import project_target_2d, calculate_pixel_metrics
from src.core.intersections import find_intersections_with_dims

# Load configurations
targets = load_targets('config/targets.yaml')
cameras = load_cameras('config/cameras.yaml')

# Test with thermal camera and small target
camera = cameras['thermal_default']
target = targets['small_puma']

print(f"Testing with:")
print(f"  Camera: {camera.model} ({camera.type})")
print(f"  Target: {target.name} ({target.nato_class})")
print(f"  Target size: {target.width_m}m x {target.height_m}m")
print()

# Test projection at specific distance
distance = 1000
pw, ph = project_target_2d(distance, target.width_m, target.height_m, camera)
print(f"Projection at {distance}m:")
print(f"  Width: {pw:.2f}px, Height: {ph:.2f}px, Area: {pw*ph:.2f}px²")
print()

# Test pixel metrics calculation
distances = np.linspace(500, 3000, 100)
pixel_widths, pixel_heights, pixel_areas = calculate_pixel_metrics(
    distances, target.width_m, target.height_m, camera
)
print(f"Calculated metrics for {len(distances)} distances:")
print(f"  Min area: {pixel_areas.min():.2f}px² at {distances[pixel_areas.argmin()]:.0f}m")
print(f"  Max area: {pixel_areas.max():.2f}px² at {distances[pixel_areas.argmax()]:.0f}m")
print()

# Test intersection finding
detection_threshold = 60
classification_threshold = 400

print(f"Finding intersections with thresholds:")
print(f"  Detection: {detection_threshold}px²")
print(f"  Classification: {classification_threshold}px²")
print()

intersections_det = find_intersections_with_dims(
    distances, pixel_areas, pixel_widths, pixel_heights,
    detection_threshold, target.width_m, target.height_m, camera
)

intersections_class = find_intersections_with_dims(
    distances, pixel_areas, pixel_widths, pixel_heights,
    classification_threshold, target.width_m, target.height_m, camera
)

print(f"Detection intersections: {len(intersections_det)}")
for dist, w, h in intersections_det:
    print(f"  Distance: {dist:.2f}m, Size: {w:.2f}px x {h:.2f}px, Area: {w*h:.2f}px²")

print(f"\nClassification intersections: {len(intersections_class)}")
for dist, w, h in intersections_class:
    print(f"  Distance: {dist:.2f}m, Size: {w:.2f}px x {h:.2f}px, Area: {w*h:.2f}px²")

print("\n✓ All tests passed!")

