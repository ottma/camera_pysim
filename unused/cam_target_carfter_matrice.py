import math
import numpy as np
import matplotlib.pyplot as plt


def project_target_2d(
    distance_m: float,
    target_width_m: float,
    target_height_m: float,
    h_fov_deg: float,
    v_fov_deg: float,
    sensor_width_px: int,
    sensor_height_px: int
):
    """
    Computes the projected target width and height in pixels for a 2D image
    using a pinhole camera model and exact trig (no small-angle approximation).
    """

    if distance_m <= 0:
        raise ValueError("distance_m must be > 0")

    # Convert FOVs to radians
    h_fov_rad = math.radians(h_fov_deg)
    v_fov_rad = math.radians(v_fov_deg)

    # Angular width and height of the target:
    # theta = 2 * atan( (size/2) / distance )
    theta_w = 2 * math.atan((target_width_m / 2.0) / distance_m)
    theta_h = 2 * math.atan((target_height_m / 2.0) / distance_m)

    # Fractions of the horizontal and vertical FOV
    frac_w = theta_w / h_fov_rad
    frac_h = theta_h / v_fov_rad

    # Pixel projection
    pixel_width = frac_w * sensor_width_px
    pixel_height = frac_h * sensor_height_px

    # Clamp to valid sensor range
    pixel_width = max(0.0, min(pixel_width, float(sensor_width_px)))
    pixel_height = max(0.0, min(pixel_height, float(sensor_height_px)))

    return pixel_width, pixel_height

def plot_curves(target_width_min, pixel_areas_min, pixel_areas_max, distances, target_type, classification_pixel_area, detection_pixel_area, camera_type, h_fov_deg, save_fig):
    plt.figure()
    plt.plot(distances, pixel_areas_min, color = "blue")
    plt.plot(distances, pixel_areas_max, color = "magenta")
    plt.xlabel("Distance [m]")
    plt.ylabel("Pixel area [px^2]")
    plt.title(f"{target_type} UAV target pixel area vs distance. {camera_type} camera.")
    plt.axhline(y=classification_pixel_area, color='#862633', linestyle='--', linewidth=1)
    plt.axhline(y=detection_pixel_area, color='red', linestyle='--', linewidth=1)
    plt.xlim([distances[0], distances[-1]])
    plt.ylim(0)
    plt.grid(True)
    if save_fig:
        figure_name = f"{target_type} UAV pixel area {camera_type}_fov{h_fov_deg}.png"
        plt.savefig(figure_name)
    plt.show()

'''
def initialize_parameters(target_type): #Default params
    if target_type == "Small":
        target_width_min  = 1.37
        target_height_min = 0.5
        target_width_max  = 4.2
        target_height_max = 0.65
        d_min = 1000
        d_max = 6000
    elif target_type == "Mini":
        target_width_min  = 1.3
        target_height_min = 0.2
        target_width_max  = 2.8
        target_height_max = 0.25
        d_min = 1000
        d_max = 4000
    elif target_type == "Micro":
        target_width_min  = 0.153
        target_height_min = 0.04
        target_width_max  = 1.0
        target_height_max = 0.108
        d_min = 200
        d_max = 1000
    else:
        raise ValueError("Target type incorrect")
    return target_width_min, target_height_min, target_width_max, target_height_max, d_min, d_max
'''
def initialize_parameters(target_type): #EDF Params
    if target_type == "Small":
        target_width_min  = 2.8
        target_height_min = 0.35
        target_min_name = "AeroVironment Puma RQ20 2.8 x 0.34m"
        target_width_max  = 4.2
        target_height_max = 0.65
        d_min = 2000
        d_max = 30000
    elif target_type == "Mini":
        target_width_min  = 0.585
        target_height_min = 0.215
        target_min_name = "DJI Matrice 30T 0.585 x 0.215m"
        target_width_max  = 2.8
        target_height_max = 0.25
        d_min = 500
        d_max = 10000
    elif target_type == "Micro":
        target_width_min  = 0.362
        target_height_min = 0.072
        target_min_name = "DJI Mini 3 0.362 x 0.072m"
        target_width_max  = 1.0
        target_height_max = 0.108
        d_min = 200
        d_max = 6000
    else:
        raise ValueError("Target type incorrect")
    return target_width_min, target_height_min, target_width_max, target_height_max, d_min, d_max, target_min_name


def calculate_pixels(distances, target_width, target_height):
    pixel_widths = []
    pixel_heights = []
    pixel_areas = []
    
    for d in distances:
        pw, ph = project_target_2d(
            d,
            target_width,
            target_height,
            h_fov_deg,
            v_fov_deg,
            sensor_width_px,
            sensor_height_px
        )
        pixel_widths.append(pw)
        pixel_heights.append(ph)
        pixel_areas.append(pw * ph)  # approximate pixel footprint (bounding box)

    return np.array(pixel_widths), np.array(pixel_heights), np.array(pixel_areas)


def find_intersection_distance(target_width, target_height, threshold, d_min, d_max):
    """
    Find the distance where pixel_area equals threshold using binary search.
    Returns (distance, pixel_width, pixel_height) or None if not found.
    """
    # Binary search for the intersection
    low = max(1.0, d_min * 0.1)  # Start from closer distance
    high = d_max * 1.1
    
    # Check if threshold is achievable
    pw_low, ph_low = project_target_2d(low, target_width, target_height, h_fov_deg, v_fov_deg, sensor_width_px, sensor_height_px)
    area_low = pw_low * ph_low
    
    pw_high, ph_high = project_target_2d(high, target_width, target_height, h_fov_deg, v_fov_deg, sensor_width_px, sensor_height_px)
    area_high = pw_high * ph_high
    
    # If threshold is not between low and high, no intersection
    if not (min(area_low, area_high) <= threshold <= max(area_low, area_high)):
        return None
    
    # Binary search
    for _ in range(50):  # Max iterations
        mid = (low + high) / 2.0
        pw_mid, ph_mid = project_target_2d(mid, target_width, target_height, h_fov_deg, v_fov_deg, sensor_width_px, sensor_height_px)
        area_mid = pw_mid * ph_mid
        
        if abs(area_mid - threshold) < 1e-6:
            return (mid, pw_mid, ph_mid)
        
        if area_mid > threshold:
            low = mid
        else:
            high = mid
    
    # Final check
    pw_final, ph_final = project_target_2d((low + high) / 2.0, target_width, target_height, h_fov_deg, v_fov_deg, sensor_width_px, sensor_height_px)
    area_final = pw_final * ph_final
    if abs(area_final - threshold) < 1e-3:
        return ((low + high) / 2.0, pw_final, ph_final)
    
    return None


def find_intersections_with_dims(distances, pixel_areas, pixel_widths, pixel_heights, threshold, target_width, target_height):
    """
    Find intersection points between pixel_areas curve and threshold line.
    Returns list of (distance, pixel_width, pixel_height) tuples.
    If curve starts above threshold, calculates intersection at closer distance.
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
        result = find_intersection_distance(target_width, target_height, threshold, distances[0] * 0.1, distances[0])
        if result:
            intersections.append(result)
    
    # If curve starts below threshold and stays below, find intersection at farther distance
    if diff[0] < 0 and diff[-1] < 0:
        # Curve is entirely below threshold - intersection is at farther distance
        result = find_intersection_distance(target_width, target_height, threshold, distances[-1], distances[-1] * 2.0)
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


def generate_report(all_intersections, camera_type, h_fov_deg):
    """
    Generate a tabulated report of intersection points.
    all_intersections is a dict: {target_type: {curve_type: {threshold_type: [(distance, width, height), ...]}}}
    """
    print("\n" + "="*80)
    print(f"INTERSECTION POINTS REPORT - {camera_type} Camera (FOV: {h_fov_deg}°)")
    print("="*80)
    
    for target_type in sorted(all_intersections.keys()):
        print(f"\n{target_type} UAV:")
        data = all_intersections[target_type]
        if 'target_min_name' in data:
            print(f"Minimum Target: {data['target_min_name']}")
        print("-" * 80)
        
        # Prepare table data
        table_rows = []
        
        for curve_type in ['min', 'max']:
            if curve_type in data:
                for threshold_type in ['detection', 'classification']:
                    if threshold_type in data[curve_type]:
                        for distance, width, height in data[curve_type][threshold_type]:
                            area = width * height
                            table_rows.append({
                                'curve': f'{target_type} ({curve_type})',
                                'threshold': threshold_type,
                                'distance': distance,
                                'width': width,
                                'height': height,
                                'area': area
                            })
        
        if table_rows:
            # Print header
            print(f"{'Curve':<20} {'Threshold':<15} {'Distance [m]':<15} {'Width [px]':<15} {'Height [px]':<15} {'Area [px²]':<15} {'Bounding Box':<20}")
            print("-" * 100)
            
            # Print rows
            for row in sorted(table_rows, key=lambda x: (x['threshold'], x['distance'])):
                bbox = f"{row['width']:.2f} x {row['height']:.2f}"
                print(f"{row['curve']:<20} {row['threshold']:<15} {row['distance']:<15.2f} {row['width']:<15.2f} {row['height']:<15.2f} {row['area']:<15.2f} {bbox:<20}")
        else:
            print("  No intersections found in the specified distance range.")
    
    print("\n" + "="*80)


###### MAIN #######

save_fig = True

#camera_type = "EO"
camera_type = "Thermal"

#classification_pixel_area = 1600 #Default value for runs
#detection_pixel_area = 1000 #Default value for runs

classification_pixel_area = 400 #Default value for runs
detection_pixel_area = 60 #Default value for runs

target_types = ["Small", "Mini", "Micro"]

if camera_type == "EO":
    sensor_width_px  = 1920
    sensor_height_px = 1080
    h_fov_deg = 0.27   # horizontal FOV
    v_fov_deg = 0.27   # vertical FOV
elif camera_type == "Thermal":
    sensor_width_px = 640
    sensor_height_px = 512
    h_fov_deg = 0.61   # horizontal FOV
    v_fov_deg = 0.61   # vertical FOV
else:
    raise ValueError("Wrong camera type!")

num_points = 1000

# Dictionary to store all intersections for report generation
all_intersections = {}

for target_type in target_types:
    target_width_min, target_height_min, target_width_max, target_height_max, d_min, d_max, target_min_name = initialize_parameters(target_type)
    distances = np.linspace(d_min, d_max, num_points)
    pixel_widths_min, pixel_heights_min, pixel_areas_min = calculate_pixels(distances, target_width_min, target_height_min)
    pixel_widths_max, pixel_heights_max, pixel_areas_max = calculate_pixels(distances, target_width_max, target_height_max)
    
    # Find intersections for min curve
    intersections_min = {
        'detection': find_intersections_with_dims(distances, pixel_areas_min, pixel_widths_min, pixel_heights_min, detection_pixel_area, target_width_min, target_height_min),
        'classification': find_intersections_with_dims(distances, pixel_areas_min, pixel_widths_min, pixel_heights_min, classification_pixel_area, target_width_min, target_height_min)
    }
    
    # Find intersections for max curve
    intersections_max = {
        'detection': find_intersections_with_dims(distances, pixel_areas_max, pixel_widths_max, pixel_heights_max, detection_pixel_area, target_width_max, target_height_max),
        'classification': find_intersections_with_dims(distances, pixel_areas_max, pixel_widths_max, pixel_heights_max, classification_pixel_area, target_width_max, target_height_max)
    }
    
    # Store intersections
    all_intersections[target_type] = {
        'min': intersections_min,
        'max': intersections_max,
        'target_min_name': target_min_name
    }
    
    plot_curves(target_width_min, pixel_areas_min, pixel_areas_max, distances, target_type, classification_pixel_area, detection_pixel_area, camera_type, h_fov_deg, save_fig)

# Generate and print the report
generate_report(all_intersections, camera_type, h_fov_deg)