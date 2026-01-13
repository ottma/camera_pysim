"""
Console reporting functions for camera target analysis.
"""
from ..data.models import Camera


def generate_console_report(all_intersections: dict, camera: Camera):
    """
    Generate a tabulated report of intersection points.
    
    Args:
        all_intersections: Dictionary mapping target_id to intersection data
        camera: Camera object used for analysis
    """
    print("\n" + "="*100)
    print(f"INTERSECTION POINTS REPORT - {camera.model} ({camera.type}) Camera (FOV: {camera.fov_horizontal_deg}°)")
    print("="*100)
    
    for target_id in sorted(all_intersections.keys()):
        data = all_intersections[target_id]
        target_name = data.get('target_name', target_id)
        nato_class = data.get('target_nato_class', '')
        
        print(f"\n{target_name} ({nato_class}):")
        print("-" * 100)
        
        # Prepare table data
        table_rows = []
        
        for curve_type in ['min', 'max']:
            if curve_type in data:
                for threshold_type in ['detection', 'classification']:
                    if threshold_type in data[curve_type]:
                        for distance, width, height in data[curve_type][threshold_type]:
                            area = width * height
                            table_rows.append({
                                'curve': f'{target_name} ({curve_type})',
                                'threshold': threshold_type,
                                'distance': distance,
                                'width': width,
                                'height': height,
                                'area': area
                            })
        
        if table_rows:
            # Print header
            print(f"{'Curve':<30} {'Threshold':<15} {'Distance [m]':<15} {'Width [px]':<15} {'Height [px]':<15} {'Area [px²]':<15} {'Bounding Box':<20}")
            print("-" * 100)
            
            # Print rows
            for row in sorted(table_rows, key=lambda x: (x['threshold'], x['distance'])):
                bbox = f"{row['width']:.2f} x {row['height']:.2f}"
                print(f"{row['curve']:<30} {row['threshold']:<15} {row['distance']:<15.2f} {row['width']:<15.2f} {row['height']:<15.2f} {row['area']:<15.2f} {bbox:<20}")
        else:
            print("  No intersections found in the specified distance range.")
    
    print("\n" + "="*100)

