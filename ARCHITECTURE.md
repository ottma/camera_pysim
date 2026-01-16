# Camera Target Analysis - Architecture Plan

> **⚠️ INTERNAL USE ONLY** - This tool is for internal use only and is not intended for external distribution.

## Current State Analysis

### Issues with Current Code
1. **Hardcoded Configuration**: Targets and cameras are hardcoded in Python functions
2. **Tight Coupling**: Calculation, plotting, and reporting are all mixed together
3. **No Data Persistence**: No way to save or compare previous runs
4. **No User Interface**: Command-line only, requires code changes to modify parameters
5. **No Export Capability**: Results only printed to console, not easily exportable

### Current Components
- `project_target_2d()`: Core calculation function (good, should keep)
- `initialize_parameters()`: Hardcoded target data (needs extraction)
- Camera config: Hardcoded in main section (needs extraction)
- `calculate_pixels()`: Calculation logic (good)
- `find_intersections_*()`: Intersection finding (good)
- `plot_curves()`: Visualization (should be separated)
- `generate_report()`: Reporting (should support multiple formats)

---

## Proposed Architecture

### Phase 1: Data Separation & Modularization

#### 1.1 File Structure
```
camera_pysim/
├── config/
│   ├── targets.yaml          # Target definitions
│   └── cameras.yaml          # Camera specifications
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── projection.py     # project_target_2d, calculate_pixels
│   │   └── intersections.py  # find_intersections functions
│   ├── data/
│   │   ├── __init__.py
│   │   ├── loaders.py         # Load YAML configs
│   │   └── models.py         # Data classes for Camera, Target
│   ├── visualization/
│   │   ├── __init__.py
│   │   └── plotting.py       # plot_curves function
│   └── reporting/
│       ├── __init__.py
│       ├── console.py        # Console report generator
│       ├── excel.py          # Excel export
│       └── csv.py            # CSV export (Excel-friendly)
├── data/
│   └── runs/                 # JSON files for run history
├── cam_target.py            # CLI entry point (refactored)
├── app.py                    # Web interface entry point
└── requirements.txt
```

#### 1.2 YAML Configuration Files

**config/targets.yaml**
```yaml
targets:
  - id: "puma_rq20"
    name: "AeroVironment Puma RQ20"
    width_m: 2.8
    height_m: 0.35
    nato_class: "small"
  
  - id: "dji_inspire_3"
    name: "DJI Inspire 3"
    width_m: 0.708
    height_m: 0.176
    nato_class: "mini"
  
  - id: "dji_mini_3"
    name: "DJI Mini 3"
    width_m: 0.362
    height_m: 0.072
    nato_class: "micro"
```

**Note**: Targets are defined as a simple list with id, name, dimensions, and NATO class. For calculations, the system will use the provided dimensions for both min and max curves (representing the target at its specified size). If operational size variations are needed, they can be added as separate target entries or handled via configuration overrides in the web UI.

**config/cameras.yaml**
```yaml
cameras:
  - id: "eo_default"
    model: "EO Camera Model XYZ"
    type: "EO"
    sensor:
      width_px: 1920
      height_px: 1080
    fov:
      horizontal_deg: 0.27
      vertical_deg: 0.27
    description: "Default EO camera configuration"
  
  - id: "thermal_default"
    model: "Thermal Camera Model ABC"
    type: "Thermal"
    sensor:
      width_px: 640
      height_px: 512
    fov:
      horizontal_deg: 0.61
      vertical_deg: 0.61
    description: "Default thermal camera configuration"
  
  - id: "thermal_wide"
    model: "Thermal Camera Model DEF"
    type: "Thermal"
    sensor:
      width_px: 1280
      height_px: 1024
    fov:
      horizontal_deg: 1.2
      vertical_deg: 1.2
    description: "Wide FOV thermal camera"
```

#### 1.3 Data Models

**src/data/models.py**
```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Target:
    id: str
    name: str
    width_m: float
    height_m: float
    nato_class: str  # "small", "mini", or "micro"

@dataclass
class Camera:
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
    camera_id: str
    target_ids: list[str]
    detection_threshold_px2: float
    classification_threshold_px2: float
    num_points: int = 1000

@dataclass
class IntersectionPoint:
    distance_m: float
    width_px: float
    height_px: float
    area_px2: float
    threshold_type: str  # "detection" or "classification"
    curve_type: str  # "min" or "max"

@dataclass
class RunResult:
    config: RunConfiguration
    timestamp: str
    intersections: dict[str, list[IntersectionPoint]]  # target_id -> intersections
    metadata: dict  # Additional info
```

---

### Phase 2: Core Refactoring

#### 2.1 Module Responsibilities

**core/projection.py**
- `project_target_2d()` - Keep as is
- `calculate_pixel_metrics()` - Refactor from `calculate_pixels()`
- Accept Camera object instead of individual parameters

**core/intersections.py**
- `find_intersection_distance()` - Keep logic, accept Camera object
- `find_intersections_with_dims()` - Keep logic, accept Camera object

**data/loaders.py**
- `load_targets(yaml_path)` - Load and parse targets.yaml
- `load_cameras(yaml_path)` - Load and parse cameras.yaml
- Return list of Target/Camera objects

**visualization/plotting.py**
- `plot_target_analysis()` - Refactored from `plot_curves()`
- Accept RunResult or raw data
- Return figure object (for web display) or save to file

**reporting/console.py**
- `generate_console_report()` - Refactored from `generate_report()`
- Accept RunResult object

**reporting/csv.py**
- `generate_csv_report()` - Generate tab-separated or comma-separated output
- Excel-friendly format with proper headers
- Include all intersection data in tabular format

**reporting/excel.py**
- `generate_excel_report()` - Direct Excel file generation (optional)
- Use openpyxl or xlsxwriter

---

### Phase 3: Run History & Persistence

#### 3.1 Run Storage Format

**data/runs/{timestamp}_{camera_id}.json**
```json
{
  "run_id": "2024-01-15T10:30:00_Thermal_Wide",
  "timestamp": "2024-01-15T10:30:00",
  "config": {
    "camera_id": "Thermal_Wide",
    "target_ids": ["Small", "Mini", "Micro"],
    "detection_threshold_px2": 60,
    "classification_threshold_px2": 400,
    "num_points": 1000
  },
  "results": {
    "Small": {
      "min": {
        "detection": [
          {"distance_m": 2206.26, "width_px": 20.06, "height_px": 2.99, "area_px2": 59.98}
        ],
        "classification": [...]
      },
      "max": {...}
    },
    ...
  },
  "metadata": {
    "target_min_names": {
      "Small": "AeroVironment Puma RQ20 2.8 x 0.34m",
      ...
    }
  }
}
```

#### 3.2 History Management

**src/data/history.py**
- `save_run_result(result: RunResult)` - Save to JSON
- `load_run_history()` - Load all runs
- `load_run_by_id(run_id)` - Load specific run
- `compare_runs(run_ids: list)` - Compare multiple runs
- `get_runs_by_camera(camera_id)` - Filter runs by camera
- `get_runs_by_target(target_id)` - Filter runs by target

---

### Phase 4: Web Interface

#### 4.1 Technology Stack
- **Backend**: FastAPI (modern, async, auto-docs, good for API-first approach)
- **Frontend**: 
  - HTML + JavaScript (vanilla with Fetch API for dynamic updates without page refresh)
  - Use Alpine.js for reactive UI components (lightweight, no build step)
- **Charts**: Plotly.js (interactive plots with zoom, pan, hover)
- **Tables**: DataTables.js (for sortable, filterable tables)
- **Deployment**: Docker with ARM support for Mac (multi-arch build)

#### 4.2 Web Interface Features

**Main Page (`/`)**
- Camera selection dropdown (from cameras.yaml)
- Target selection (multi-select checkboxes, from targets.yaml)
- Threshold inputs (detection, classification)
- "Run Analysis" button
- Recent runs list (last 10)

**Results Page (`/results/<run_id>`)**
- Interactive plot (Plotly.js)
- Tabulated results table (sortable, filterable)
- Export buttons:
  - Copy to Clipboard (tab-separated for Excel)
  - Download CSV
  - Download Excel (if implemented)
- Comparison mode (select multiple runs to compare)

**History Page (`/history`)**
- Table of all previous runs
- Filter by camera, target, date range
- Compare selected runs (focus on max distances)
- Delete runs

**Camera Management (`/cameras`)**
- List all cameras from YAML
- Add new camera via web form (saves to cameras.yaml)
- Edit existing camera (updates cameras.yaml)
- Delete camera (removes from cameras.yaml)
- Manual YAML editing also supported (file watcher or manual reload)

**Comparison View (`/compare?runs=id1,id2,id3`)**
- Focus: Maximum classification and detection distances between cameras
- Comparison table showing:
  - Camera name
  - Target (with NATO class)
  - Max detection distance (m) - for both min and max curves
  - Max classification distance (m) - for both min and max curves
  - Difference between cameras (delta)
- Overlaid interactive plots (Plotly.js) showing distance curves
- Summary statistics: Best performing camera per target

**Comparison Logic**:
- For each target, find the maximum distance where pixel area >= threshold
- Compare across selected camera runs
- Show both min and max curve results (gives range of performance)
- Calculate delta (difference) between cameras
- Highlight best performing camera per target/threshold combination

#### 4.3 API Endpoints (FastAPI)

```
GET  /api/cameras          - List all cameras
POST /api/cameras          - Add new camera (saves to YAML)
PUT  /api/cameras/{id}     - Update camera (updates YAML)
DELETE /api/cameras/{id}   - Delete camera (removes from YAML)
GET  /api/targets          - List all targets
POST /api/analyze          - Run analysis, return results
GET  /api/runs             - List all runs
GET  /api/runs/{run_id}    - Get specific run
GET  /api/runs/{run_id}/export - Export run as CSV
GET  /api/compare?runs=... - Compare multiple runs (focus on max distances)
```

---

### Phase 5: Excel Export Format

#### 5.1 Tabular Format (Copy-Paste Friendly)

**Format 1: Single Run Export**
```
Camera: Thermal_Wide | Detection Threshold: 60 px² | Classification Threshold: 400 px²
Run Date: 2024-01-15 10:30:00

Target	Curve	Threshold	Distance (m)	Width (px)	Height (px)	Area (px²)	Bounding Box
Small	min	detection	2206.26	20.06	2.99	59.98	20.06 x 2.99
Small	min	classification	5239.56	65.32	6.12	399.76	65.32 x 6.12
Small	max	classification	8745.07	58.70	6.81	399.75	58.70 x 6.81
Mini	min	detection	...
...
```

**Format 2: Comparison Export (Max Distances Focus)**
```
Comparison: Thermal_Wide vs EO_Default
Date Range: 2024-01-15 to 2024-01-16

Camera	Target	NATO Class	Max Detection Distance (m) - Min	Max Detection Distance (m) - Max	Max Classification Distance (m) - Min	Max Classification Distance (m) - Max
Thermal_Wide	Small	small	2206.26	1850.45	5239.56	8745.07
EO_Default	Small	small	1850.12	1650.30	4800.25	7200.50
Delta	-	-	356.14	200.15	439.31	1544.57
...
```

---

### Phase 6: Docker Deployment

#### 6.1 Docker Configuration

**Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run FastAPI app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

**docker-compose.yml**
```yaml
version: '3.8'

services:
  camera-analysis:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./config:/app/config
      - ./data:/app/data
      - ./src:/app/src
    environment:
      - PYTHONUNBUFFERED=1
    platform: linux/arm64  # For ARM Mac
```

**requirements.txt** (updated)
```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
numpy>=1.24.0
matplotlib>=3.7.0
pyyaml>=6.0
plotly>=5.17.0
python-multipart>=0.0.6
```

#### 6.2 Multi-Architecture Support
- Build for ARM64 (Apple Silicon Mac)
- Can extend to AMD64 if needed for other platforms
- Use `docker buildx` for multi-arch builds if required

---

## Implementation Plan

### Step 1: Extract Configuration (Week 1)
- [ ] Create YAML files for targets and cameras
- [ ] Create data models (Target, Camera)
- [ ] Create loaders to read YAML files
- [ ] Refactor `initialize_parameters()` to use YAML
- [ ] Refactor camera config to use YAML
- [ ] Update main script to use new structure
- [ ] Test that results match current output

### Step 2: Modularize Core (Week 1-2)
- [ ] Split into modules (core, data, visualization, reporting)
- [ ] Refactor functions to use data models
- [ ] Create RunResult data structure
- [ ] Update all functions to work with new structure
- [ ] Maintain backward compatibility for CLI

### Step 3: Add Persistence (Week 2)
- [ ] Implement run history storage (JSON)
- [ ] Create history management functions
- [ ] Add run comparison functionality
- [ ] Test data persistence

### Step 4: Enhanced Reporting (Week 2-3)
- [ ] Implement CSV export (Excel-friendly)
- [ ] Add copy-to-clipboard functionality
- [ ] Create comparison report format
- [ ] Test Excel import

### Step 5: Web Interface (Week 3-4)
- [ ] Set up FastAPI backend
- [ ] Create API endpoints (including camera CRUD)
- [ ] Build frontend (HTML/JS with Alpine.js)
- [ ] Integrate Plotly.js for interactive charts
- [ ] Add DataTables for results
- [ ] Implement history view
- [ ] Add comparison view (focus on max distances)
- [ ] Camera management UI (add/edit/delete)
- [ ] Test end-to-end

### Step 6: Docker & Deployment (Week 4)
- [ ] Create Dockerfile (ARM64 support)
- [ ] Create docker-compose.yml
- [ ] Test Docker build and run
- [ ] Verify volume mounts for config/data
- [ ] Test on ARM Mac

---

## Architecture Decisions

1. **Web Framework**: FastAPI (modern, async, auto-docs, good for API-first approach)
2. **Frontend**: HTML + JavaScript (vanilla with Alpine.js) - dynamic updates without page refresh
3. **Authentication**: None required (single-user/internal tool)
4. **Deployment**: Dockerized for ARM Mac (multi-arch support)
5. **Excel Export**: CSV format sufficient (tab-separated for easy Excel paste)
6. **Run Storage**: JSON files (simple, no database needed)
7. **Comparison Features**: Focus on maximum classification and detection distances between cameras across selected targets
   - Comparison table with max distances
   - Overlaid interactive plots
   - Summary statistics showing best performing camera per target
8. **Target/Camera Management**: Both web UI and manual YAML editing supported
   - Web UI can add/edit cameras (saves to YAML)
   - Manual YAML editing also supported
9. **Performance**: 2 cameras over 1-10 targets (lightweight, no pagination needed)
10. **Visualization**: Interactive plots (Plotly.js with zoom, pan, hover details)

---

## Next Steps

1. Review this architecture plan
2. Answer questions above
3. Prioritize features (MVP vs full implementation)
4. Begin Phase 1 implementation

