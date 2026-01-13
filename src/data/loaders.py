"""
YAML configuration loaders for targets and cameras.
"""
import yaml
from pathlib import Path
from typing import List, Dict, Optional
from .models import Target, Camera


def load_targets(yaml_path: str) -> Dict[str, Target]:
    """
    Load targets from YAML file.
    
    Args:
        yaml_path: Path to targets.yaml file
        
    Returns:
        Dictionary mapping target ID to Target object
    """
    path = Path(yaml_path)
    if not path.exists():
        raise FileNotFoundError(f"Targets YAML file not found: {yaml_path}")
    
    with open(path, 'r') as f:
        data = yaml.safe_load(f)
    
    if 'targets' not in data:
        raise ValueError("YAML file must contain 'targets' key")
    
    targets = {}
    for target_data in data['targets']:
        target = Target(
            id=target_data['id'],
            name=target_data['name'],
            width_m=target_data['width_m'],
            height_m=target_data['height_m'],
            nato_class=target_data['nato_class']
        )
        targets[target.id] = target
    
    return targets


def load_cameras(yaml_path: str) -> Dict[str, Camera]:
    """
    Load cameras from YAML file.
    
    Args:
        yaml_path: Path to cameras.yaml file
        
    Returns:
        Dictionary mapping camera ID to Camera object
    """
    path = Path(yaml_path)
    if not path.exists():
        raise FileNotFoundError(f"Cameras YAML file not found: {yaml_path}")
    
    with open(path, 'r') as f:
        data = yaml.safe_load(f)
    
    if 'cameras' not in data:
        raise ValueError("YAML file must contain 'cameras' key")
    
    cameras = {}
    for camera_data in data['cameras']:
        camera = Camera(
            id=camera_data['id'],
            model=camera_data['model'],
            type=camera_data['type'],
            sensor_width_px=camera_data['sensor']['width_px'],
            sensor_height_px=camera_data['sensor']['height_px'],
            fov_horizontal_deg=camera_data['fov']['horizontal_deg'],
            fov_vertical_deg=camera_data['fov']['vertical_deg'],
            description=camera_data.get('description')
        )
        cameras[camera.id] = camera
    
    return cameras


def get_target_by_id(targets: Dict[str, Target], target_id: str) -> Optional[Target]:
    """Get a target by its ID."""
    return targets.get(target_id)


def get_camera_by_id(cameras: Dict[str, Camera], camera_id: str) -> Optional[Camera]:
    """Get a camera by its ID."""
    return cameras.get(camera_id)

