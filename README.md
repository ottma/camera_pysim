# Camera Target Analysis

> **⚠️ INTERNAL USE ONLY** - This tool is for internal use only and is not intended for external distribution.

A web-based tool for analyzing camera detection and classification capabilities against UAV targets at various distances.

## Features

- **Multi-Camera Comparison**: Compare 2-3 cameras side-by-side
- **Interactive Charts**: Plotly.js powered visualizations
- **Run History**: Persistent storage of all analysis runs
- **CSV Export**: Excel-friendly export for further analysis
- **Web-Based Management**: Add cameras and targets via web UI
- **RESTful API**: Full API for programmatic access

## Quick Start

### Local Development

1. **Install dependencies:**
   ```bash
   conda env create -f environment.yml  # If you have one
   # Or
   pip install -r requirements.txt
   ```

2. **Start the server:**
   ```bash
   ./start_server.sh
   # Or
   conda run -n camera_pysim uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

3. **Open browser:**
   ```
   http://localhost:8000
   ```

### Docker

1. **Build the image:**
   ```bash
   docker build -t camera-analysis:latest .
   ```

2. **Run with docker-compose:**
   ```bash
   docker-compose up -d
   ```

3. **Or run directly:**
   ```bash
   docker run -p 8000:8000 \
     -v $(pwd)/config:/app/config \
     -v $(pwd)/data:/app/data \
     camera-analysis:latest
   ```

### Kubernetes Deployment

1. **Update image in deployment.yaml:**
   ```yaml
   image: your-registry/camera-analysis:latest
   ```

2. **Update ingress host:**
   ```yaml
   host: camera-analysis.yourdomain.com
   ```

3. **Deploy:**
   ```bash
   kubectl apply -k k8s/
   ```

4. **Or deploy individually:**
   ```bash
   kubectl apply -f k8s/namespace.yaml
   kubectl apply -f k8s/configmap.yaml
   kubectl apply -f k8s/pvc.yaml
   kubectl apply -f k8s/deployment.yaml
   kubectl apply -f k8s/service.yaml
   kubectl apply -f k8s/ingress.yaml
   ```

## Configuration

- **Cameras**: `config/cameras.yaml`
- **Targets**: `config/targets.yaml`

Both can be managed via the web interface or edited manually.

## API Documentation

When the server is running, visit:
- API Docs: `http://localhost:8000/docs`
- Alternative: `http://localhost:8000/redoc`

## Project Structure

```
camera_pysim/
├── app.py                 # FastAPI application
├── config/               # YAML configuration files
├── src/                  # Source code modules
│   ├── core/            # Core calculations
│   ├── data/            # Data models and loaders
│   ├── visualization/   # Plotting functions
│   └── reporting/       # Report generation
├── static/              # Web frontend
├── data/                # Runtime data (runs, exports)
├── k8s/                 # Kubernetes manifests
└── requirements.txt     # Python dependencies
```

## License

[Add your license here]

