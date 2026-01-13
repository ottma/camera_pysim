"""
Run history management and persistence.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from .models import RunConfiguration, IntersectionPoint, RunResult


class RunHistoryManager:
    """Manages saving and loading run history."""
    
    def __init__(self, runs_dir: str = "data/runs"):
        """
        Initialize history manager.
        
        Args:
            runs_dir: Directory to store run JSON files
        """
        self.runs_dir = Path(runs_dir)
        self.runs_dir.mkdir(parents=True, exist_ok=True)
    
    def _run_id_to_filename(self, run_id: str) -> Path:
        """Convert run_id to filename."""
        # Sanitize run_id for filename
        safe_id = run_id.replace(":", "-").replace("/", "-")
        return self.runs_dir / f"{safe_id}.json"
    
    def _generate_run_id(self, camera_id: str) -> str:
        """Generate a unique run ID based on timestamp and camera."""
        timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
        return f"{timestamp}_{camera_id}"
    
    def save_run_result(
        self,
        camera_id: str,
        target_ids: List[str],
        detection_threshold: float,
        classification_threshold: float,
        intersections: Dict[str, Dict],
        metadata: Optional[Dict] = None,
        num_points: int = 1000
    ) -> str:
        """
        Save a run result to JSON file.
        
        Args:
            camera_id: ID of camera used
            target_ids: List of target IDs analyzed
            detection_threshold: Detection threshold used
            classification_threshold: Classification threshold used
            intersections: Dictionary of intersection data (target_id -> intersections)
            metadata: Additional metadata
            num_points: Number of distance points calculated
            
        Returns:
            Run ID of saved run
        """
        run_id = self._generate_run_id(camera_id)
        timestamp = datetime.now().isoformat()
        
        # Convert intersections to serializable format
        results = {}
        for target_id, target_data in intersections.items():
            results[target_id] = {
                'min': {
                    'detection': [
                        {
                            'distance_m': float(d),
                            'width_px': float(w),
                            'height_px': float(h),
                            'area_px2': float(w * h)
                        }
                        for d, w, h in target_data.get('min', {}).get('detection', [])
                    ],
                    'classification': [
                        {
                            'distance_m': float(d),
                            'width_px': float(w),
                            'height_px': float(h),
                            'area_px2': float(w * h)
                        }
                        for d, w, h in target_data.get('min', {}).get('classification', [])
                    ]
                },
                'max': {
                    'detection': [
                        {
                            'distance_m': float(d),
                            'width_px': float(w),
                            'height_px': float(h),
                            'area_px2': float(w * h)
                        }
                        for d, w, h in target_data.get('max', {}).get('detection', [])
                    ],
                    'classification': [
                        {
                            'distance_m': float(d),
                            'width_px': float(w),
                            'height_px': float(h),
                            'area_px2': float(w * h)
                        }
                        for d, w, h in target_data.get('max', {}).get('classification', [])
                    ]
                }
            }
        
        run_data = {
            'run_id': run_id,
            'timestamp': timestamp,
            'config': {
                'camera_id': camera_id,
                'target_ids': target_ids,
                'detection_threshold_px2': float(detection_threshold),
                'classification_threshold_px2': float(classification_threshold),
                'num_points': num_points
            },
            'results': results,
            'metadata': metadata or {}
        }
        
        # Add metadata from intersections if available
        if metadata is None:
            run_data['metadata'] = {}
        
        # Extract target names and nato classes from intersections
        if 'target_names' not in run_data['metadata']:
            run_data['metadata']['target_names'] = {}
        if 'target_nato_classes' not in run_data['metadata']:
            run_data['metadata']['target_nato_classes'] = {}
        
        for target_id, target_data in intersections.items():
            if 'target_name' in target_data:
                run_data['metadata']['target_names'][target_id] = target_data['target_name']
            if 'target_nato_class' in target_data:
                run_data['metadata']['target_nato_classes'][target_id] = target_data['target_nato_class']
        
        # Save to file
        filename = self._run_id_to_filename(run_id)
        with open(filename, 'w') as f:
            json.dump(run_data, f, indent=2)
        
        return run_id
    
    def load_run_by_id(self, run_id: str) -> Optional[Dict]:
        """
        Load a specific run by ID.
        
        Args:
            run_id: Run ID to load
            
        Returns:
            Run data dictionary or None if not found
        """
        filename = self._run_id_to_filename(run_id)
        if not filename.exists():
            return None
        
        with open(filename, 'r') as f:
            return json.load(f)
    
    def load_all_runs(self) -> List[Dict]:
        """
        Load all runs from the runs directory.
        
        Returns:
            List of run data dictionaries, sorted by timestamp (newest first)
        """
        runs = []
        for filename in self.runs_dir.glob("*.json"):
            try:
                with open(filename, 'r') as f:
                    run_data = json.load(f)
                    runs.append(run_data)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load {filename}: {e}")
                continue
        
        # Sort by timestamp (newest first)
        runs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return runs
    
    def get_runs_by_camera(self, camera_id: str) -> List[Dict]:
        """
        Get all runs for a specific camera.
        
        Args:
            camera_id: Camera ID to filter by
            
        Returns:
            List of run data dictionaries
        """
        all_runs = self.load_all_runs()
        return [run for run in all_runs if run['config']['camera_id'] == camera_id]
    
    def get_runs_by_target(self, target_id: str) -> List[Dict]:
        """
        Get all runs that include a specific target.
        
        Args:
            target_id: Target ID to filter by
            
        Returns:
            List of run data dictionaries
        """
        all_runs = self.load_all_runs()
        return [run for run in all_runs if target_id in run['config']['target_ids']]
    
    def delete_run(self, run_id: str) -> bool:
        """
        Delete a run by ID.
        
        Args:
            run_id: Run ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        filename = self._run_id_to_filename(run_id)
        if filename.exists():
            filename.unlink()
            return True
        return False
    
    def compare_runs(self, run_ids: List[str]) -> Dict:
        """
        Compare multiple runs and extract comparison data.
        
        Args:
            run_ids: List of run IDs to compare
            
        Returns:
            Dictionary with comparison data
        """
        runs = []
        for run_id in run_ids:
            run = self.load_run_by_id(run_id)
            if run:
                runs.append(run)
        
        if not runs:
            return {'error': 'No valid runs found'}
        
        comparison = {
            'run_ids': run_ids,
            'runs': runs,
            'cameras': [run['config']['camera_id'] for run in runs],
            'targets': set(),
            'comparison_data': {}
        }
        
        # Collect all targets
        for run in runs:
            comparison['targets'].update(run['config']['target_ids'])
        
        comparison['targets'] = sorted(list(comparison['targets']))
        
        # Extract max distances for each target
        for target_id in comparison['targets']:
            comparison['comparison_data'][target_id] = {}
            for run in runs:
                camera_id = run['config']['camera_id']
                if target_id in run['results']:
                    target_results = run['results'][target_id]
                    
                    # Find max detection and classification distances
                    max_detection_min = None
                    max_detection_max = None
                    max_classification_min = None
                    max_classification_max = None
                    
                    # Min curve
                    for point in target_results['min']['detection']:
                        if max_detection_min is None or point['distance_m'] > max_detection_min:
                            max_detection_min = point['distance_m']
                    
                    for point in target_results['min']['classification']:
                        if max_classification_min is None or point['distance_m'] > max_classification_min:
                            max_classification_min = point['distance_m']
                    
                    # Max curve
                    for point in target_results['max']['detection']:
                        if max_detection_max is None or point['distance_m'] > max_detection_max:
                            max_detection_max = point['distance_m']
                    
                    for point in target_results['max']['classification']:
                        if max_classification_max is None or point['distance_m'] > max_classification_max:
                            max_classification_max = point['distance_m']
                    
                    comparison['comparison_data'][target_id][camera_id] = {
                        'max_detection_min': max_detection_min,
                        'max_detection_max': max_detection_max,
                        'max_classification_min': max_classification_min,
                        'max_classification_max': max_classification_max
                    }
        
        return comparison

