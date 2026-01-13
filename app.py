"""
FastAPI web application for Camera Target Analysis.
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import numpy as np
from pathlib import Path

from src.data.loaders import load_targets, load_cameras
from src.data.history import RunHistoryManager
from src.core.projection import calculate_pixel_metrics
from src.core.intersections import find_intersections_with_dims
from src.reporting.csv import export_run_to_csv, export_comparison_to_csv, get_csv_string
from src.reporting.clipboard import copy_csv_to_clipboard

app = FastAPI(title="Camera Target Analysis", version="1.0.0")

# CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path("static")
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


# Pydantic models for API
class AnalyzeRequest(BaseModel):
    camera_id: str
    target_ids: List[str]
    detection_threshold: float
    classification_threshold: float
    num_points: int = 1000


class CameraCreate(BaseModel):
    id: str
    model: str
    type: str
    sensor_width_px: int
    sensor_height_px: int
    fov_horizontal_deg: float
    fov_vertical_deg: float
    description: Optional[str] = None


class TargetCreate(BaseModel):
    id: str
    name: str
    width_m: float
    height_m: float
    nato_class: str  # "small", "mini", or "micro"


# API Endpoints
@app.get("/")
async def read_root():
    """Serve the main HTML page."""
    html_file = Path("static/index.html")
    if html_file.exists():
        return FileResponse(html_file)
    return HTMLResponse("<h1>Camera Target Analysis</h1><p>Please create static/index.html</p>")


@app.get("/api/cameras")
async def get_cameras():
    """Get all cameras."""
    try:
        cameras = load_cameras("config/cameras.yaml")
        return {
            "cameras": [
                {
                    "id": cam.id,
                    "model": cam.model,
                    "type": cam.type,
                    "sensor_width_px": cam.sensor_width_px,
                    "sensor_height_px": cam.sensor_height_px,
                    "fov_horizontal_deg": cam.fov_horizontal_deg,
                    "fov_vertical_deg": cam.fov_vertical_deg,
                    "description": cam.description
                }
                for cam in cameras.values()
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/targets")
async def get_targets():
    """Get all targets."""
    try:
        targets = load_targets("config/targets.yaml")
        return {
            "targets": [
                {
                    "id": tgt.id,
                    "name": tgt.name,
                    "width_m": tgt.width_m,
                    "height_m": tgt.height_m,
                    "nato_class": tgt.nato_class
                }
                for tgt in targets.values()
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze")
async def analyze(request: AnalyzeRequest):
    """Run analysis and return results."""
    try:
        # Load configurations
        targets = load_targets("config/targets.yaml")
        cameras = load_cameras("config/cameras.yaml")
        
        camera = cameras.get(request.camera_id)
        if not camera:
            raise HTTPException(status_code=404, detail=f"Camera '{request.camera_id}' not found")
        
        all_intersections = {}
        default_d_min = 200
        default_d_max = 15000
        
        for target_id in request.target_ids:
            target = targets.get(target_id)
            if not target:
                continue
            
            d_min = default_d_min
            d_max = default_d_max
            distances = np.linspace(d_min, d_max, request.num_points)
            
            # Calculate pixel metrics
            pixel_widths, pixel_heights, pixel_areas = calculate_pixel_metrics(
                distances, target.width_m, target.height_m, camera
            )
            
            # Find intersections
            intersections_detection = find_intersections_with_dims(
                distances, pixel_areas, pixel_widths, pixel_heights,
                request.detection_threshold, target.width_m, target.height_m, camera
            )
            
            intersections_classification = find_intersections_with_dims(
                distances, pixel_areas, pixel_widths, pixel_heights,
                request.classification_threshold, target.width_m, target.height_m, camera
            )
            
            # Store results
            all_intersections[target_id] = {
                'min': {
                    'detection': [(float(d), float(w), float(h)) for d, w, h in intersections_detection],
                    'classification': [(float(d), float(w), float(h)) for d, w, h in intersections_classification]
                },
                'max': {
                    'detection': [],
                    'classification': []
                },
                'target_name': target.name,
                'target_nato_class': target.nato_class,
                'distances': [float(d) for d in distances],
                'pixel_areas': [float(a) for a in pixel_areas]
            }
        
        # Save run to history
        history_manager = RunHistoryManager()
        run_id = history_manager.save_run_result(
            camera_id=request.camera_id,
            target_ids=request.target_ids,
            detection_threshold=request.detection_threshold,
            classification_threshold=request.classification_threshold,
            intersections=all_intersections,
            num_points=request.num_points
        )
        
        return {
            "run_id": run_id,
            "results": all_intersections,
            "camera": {
                "id": camera.id,
                "model": camera.model,
                "type": camera.type
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/runs")
async def get_runs():
    """Get all runs."""
    try:
        history = RunHistoryManager()
        runs = history.load_all_runs()
        return {"runs": runs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/runs/{run_id}")
async def get_run(run_id: str):
    """Get a specific run."""
    try:
        history = RunHistoryManager()
        run = history.load_run_by_id(run_id)
        if not run:
            raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
        return run
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/runs/{run_id}/export")
async def export_run(run_id: str, format: str = "csv"):
    """Export a run as CSV."""
    try:
        if format == "csv":
            csv_path = export_run_to_csv(run_id)
            return FileResponse(
                csv_path,
                media_type="text/csv",
                filename=f"{run_id}.csv",
                headers={"Content-Disposition": f"attachment; filename={run_id}.csv"}
            )
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/runs/{run_id}")
async def delete_run(run_id: str):
    """Delete a run."""
    try:
        history = RunHistoryManager()
        success = history.delete_run(run_id)
        if not success:
            raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
        return {"message": "Run deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/compare")
async def compare_runs(run_ids: str):
    """Compare multiple runs."""
    try:
        run_id_list = run_ids.split(",")
        history = RunHistoryManager()
        comparison = history.compare_runs(run_id_list)
        
        if 'error' in comparison:
            raise HTTPException(status_code=400, detail=comparison['error'])
        
        return comparison
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/compare/export")
async def export_comparison(run_ids: str):
    """Export comparison as CSV."""
    try:
        run_id_list = run_ids.split(",")
        csv_path = export_comparison_to_csv(run_id_list)
        return FileResponse(
            csv_path,
            media_type="text/csv",
            filename=f"comparison_{run_ids.replace(',', '_')}.csv",
            headers={"Content-Disposition": f"attachment; filename=comparison_{run_ids.replace(',', '_')}.csv"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/cameras")
async def create_camera(camera: CameraCreate):
    """Add a new camera (saves to YAML)."""
    try:
        import yaml
        from pathlib import Path
        
        cameras_file = Path("config/cameras.yaml")
        with open(cameras_file, 'r') as f:
            data = yaml.safe_load(f)
        
        # Check if camera ID already exists
        if any(cam.get('id') == camera.id for cam in data.get('cameras', [])):
            raise HTTPException(status_code=400, detail=f"Camera with ID '{camera.id}' already exists")
        
        # Add new camera
        new_camera = {
            'id': camera.id,
            'model': camera.model,
            'type': camera.type,
            'sensor': {
                'width_px': camera.sensor_width_px,
                'height_px': camera.sensor_height_px
            },
            'fov': {
                'horizontal_deg': camera.fov_horizontal_deg,
                'vertical_deg': camera.fov_vertical_deg
            },
            'description': camera.description
        }
        
        data['cameras'].append(new_camera)
        
        with open(cameras_file, 'w') as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)
        
        return {"message": "Camera created successfully", "camera": new_camera}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/targets")
async def create_target(target: TargetCreate):
    """Add a new target (saves to YAML)."""
    try:
        import yaml
        from pathlib import Path
        
        # Validate NATO class
        valid_nato_classes = ['small', 'mini', 'micro']
        if target.nato_class.lower() not in valid_nato_classes:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid NATO class. Must be one of: {', '.join(valid_nato_classes)}"
            )
        
        targets_file = Path("config/targets.yaml")
        with open(targets_file, 'r') as f:
            data = yaml.safe_load(f)
        
        # Check if target ID already exists
        if any(tgt.get('id') == target.id for tgt in data.get('targets', [])):
            raise HTTPException(status_code=400, detail=f"Target with ID '{target.id}' already exists")
        
        # Add new target
        new_target = {
            'id': target.id,
            'name': target.name,
            'width_m': target.width_m,
            'height_m': target.height_m,
            'nato_class': target.nato_class.lower()
        }
        
        data['targets'].append(new_target)
        
        with open(targets_file, 'w') as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)
        
        return {"message": "Target created successfully", "target": new_target}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

