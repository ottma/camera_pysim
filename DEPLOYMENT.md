# Deployment Guide

## Docker Deployment

### Build Image

```bash
# Basic build
docker build -t camera-analysis:latest .

# Multi-architecture build (for ARM64 Mac and AMD64 servers)
docker buildx build --platform linux/amd64,linux/arm64 \
  -t your-registry/camera-analysis:latest \
  --push .
```

### Run with Docker

```bash
# Simple run
docker run -p 8000:8000 \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/data:/app/data \
  camera-analysis:latest

# With docker-compose
docker-compose up -d
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (1.20+)
- kubectl configured
- Persistent volume provisioner
- Ingress controller (optional)

### Step 1: Build and Push Image

```bash
# Build image
docker build -t your-registry/camera-analysis:latest .

# Push to registry
docker push your-registry/camera-analysis:latest
```

### Step 2: Update Kubernetes Manifests

1. **Update image in `k8s/deployment.yaml`:**
   ```yaml
   image: your-registry/camera-analysis:latest
   ```

2. **Update ingress host in `k8s/ingress.yaml`:**
   ```yaml
   host: camera-analysis.yourdomain.com
   ```

3. **Configure storage class in `k8s/pvc.yaml` if needed:**
   ```yaml
   storageClassName: your-storage-class
   ```

### Step 3: Deploy

```bash
# Using Kustomize (recommended)
kubectl apply -k k8s/

# Or manually
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

### Step 4: Initialize Configuration

Copy your config files to the PVC:

```bash
# Get pod name
POD_NAME=$(kubectl get pods -n camera-analysis -l app=camera-analysis -o jsonpath='{.items[0].metadata.name}')

# Copy config files
kubectl cp config/targets.yaml camera-analysis/$POD_NAME:/app/config/targets.yaml
kubectl cp config/cameras.yaml camera-analysis/$POD_NAME:/app/config/cameras.yaml
```

Or use the web UI to add cameras and targets after deployment.

### Step 5: Access Application

**Option A: Port Forward (for testing)**
```bash
kubectl port-forward -n camera-analysis svc/camera-analysis 8000:80
# Access: http://localhost:8000
```

**Option B: LoadBalancer**
Change service type in `k8s/service.yaml` to `LoadBalancer`:
```yaml
type: LoadBalancer
```

**Option C: Ingress**
After configuring ingress, access via your domain:
```
http://camera-analysis.yourdomain.com
```

## Configuration Management

### Initial Setup

Config files should be in the PVC at:
- `/app/config/targets.yaml`
- `/app/config/cameras.yaml`

### Updates

- **Via Web UI**: Recommended - changes are saved directly to YAML
- **Manual**: Edit YAML files in PVC (requires pod restart or exec into pod)

### Backup

```bash
# Backup config
kubectl exec -n camera-analysis deployment/camera-analysis -- \
  tar czf /tmp/config-backup.tar.gz /app/config

kubectl cp camera-analysis/$(kubectl get pods -n camera-analysis -l app=camera-analysis -o jsonpath='{.items[0].metadata.name}'):/tmp/config-backup.tar.gz ./config-backup.tar.gz

# Backup data
kubectl exec -n camera-analysis deployment/camera-analysis -- \
  tar czf /tmp/data-backup.tar.gz /app/data

kubectl cp camera-analysis/$(kubectl get pods -n camera-analysis -l app=camera-analysis -o jsonpath='{.items[0].metadata.name}'):/tmp/data-backup.tar.gz ./data-backup.tar.gz
```

## Scaling

**Single Replica (Default)**
- Uses ReadWriteOnce PVC
- Suitable for most use cases

**Multiple Replicas**
For high availability, you need:
1. ReadWriteMany storage class, OR
2. Shared database for run history, OR
3. File sync solution

To scale:
```bash
kubectl scale deployment/camera-analysis --replicas=3 -n camera-analysis
```

## Monitoring

### Check Status
```bash
kubectl get all -n camera-analysis
```

### View Logs
```bash
kubectl logs -f deployment/camera-analysis -n camera-analysis
```

### Check Resources
```bash
kubectl top pod -n camera-analysis
```

## Troubleshooting

### Pod Not Starting
```bash
kubectl describe pod <pod-name> -n camera-analysis
kubectl logs <pod-name> -n camera-analysis
```

### PVC Issues
```bash
kubectl get pvc -n camera-analysis
kubectl describe pvc camera-analysis-data -n camera-analysis
```

### Service Not Accessible
```bash
kubectl get endpoints -n camera-analysis
kubectl describe svc camera-analysis -n camera-analysis
```

### Config Files Missing
```bash
# Exec into pod
kubectl exec -it -n camera-analysis deployment/camera-analysis -- sh

# Check files
ls -la /app/config/
ls -la /app/data/
```

## CI/CD Integration

### GitHub Actions

The `.github/workflows/docker-build.yml` file provides:
- Automatic Docker image builds
- Multi-architecture support (AMD64, ARM64)
- Push to registry on main/develop branches

**Setup:**
1. Add secrets to GitHub:
   - `DOCKER_USERNAME`
   - `DOCKER_PASSWORD`
2. Update registry in workflow file
3. Push to trigger build

### GitLab CI

Create `.gitlab-ci.yml`:
```yaml
build:
  stage: build
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
```

## Security Considerations

1. **TLS/HTTPS**: Configure TLS in ingress for production
2. **Authentication**: Consider adding authentication layer (not included)
3. **Resource Limits**: Adjust in deployment.yaml based on usage
4. **Network Policies**: Add network policies to restrict access
5. **Secrets**: Use Kubernetes secrets for sensitive data if needed

## Production Checklist

- [ ] Update image registry in deployment.yaml
- [ ] Configure ingress with proper domain and TLS
- [ ] Set appropriate resource limits
- [ ] Configure persistent storage
- [ ] Set up monitoring/alerting
- [ ] Configure backup strategy
- [ ] Test scaling
- [ ] Review security settings
- [ ] Document access procedures for team

