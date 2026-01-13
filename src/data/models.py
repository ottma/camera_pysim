"""
Data models for Camera Target Analysis system.
"""
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Target:
    """Represents a UAV target with dimensions and NATO classification."""
    id: str
    name: str
    width_m: float
    height_m: float
    nato_class: str  # "small", "mini", or "micro"


@dataclass
class Camera:
    """Represents a camera with sensor and FOV specifications."""
    id: str
    model: str
    type: str  # "EO" or "Thermal"
    sensor_width_px: int
    sensor_height_px: int
    fov_horizontal_deg: float
    fov_vertical_deg: float
    description: Optional[str] = None


@dataclass
class RunConfiguration:
    """Configuration for a single analysis run."""
    camera_id: str
    target_ids: List[str]
    detection_threshold_px2: float
    classification_threshold_px2: float
    num_points: int = 1000


@dataclass
class IntersectionPoint:
    """Represents an intersection point between pixel area curve and threshold."""
    distance_m: float
    width_px: float
    height_px: float
    area_px2: float
    threshold_type: str  # "detection" or "classification"
    curve_type: str  # "min" or "max"


@dataclass
class RunResult:
    """Results from a single analysis run."""
    config: RunConfiguration
    timestamp: str
    intersections: dict[str, List[IntersectionPoint]]  # target_id -> intersections
    metadata: dict  # Additional info

