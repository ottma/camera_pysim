# Kubernetes Deployment Guide

## Prerequisites

- Kubernetes cluster (1.20+)
- kubectl configured
- Persistent volume provisioner (for data storage)
- Ingress controller (optional, for external access)

## Quick Deployment

### Option 1: Using Kustomize (Recommended)

```bash
# Update image in kustomization.yaml if needed
kubectl apply -k k8s/
```

### Option 2: Manual Deployment

```bash
# 1. Create namespace
kubectl apply -f k8s/namespace.yaml

# 2. Create persistent volume claim
kubectl apply -f k8s/pvc.yaml

# 3. Create configmap (optional)
kubectl apply -f k8s/configmap.yaml

# 4. Deploy application
kubectl apply -f k8s/deployment.yaml

# 5. Create service
kubectl apply -f k8s/service.yaml

# 6. Create ingress (optional, for external access)
kubectl apply -f k8s/ingress.yaml
```

## Configuration

### 1. Update Image

Edit `k8s/deployment.yaml`:
```yaml
image: your-registry/camera-analysis:latest
```

### 2. Configure Ingress

Edit `k8s/ingress.yaml`:
- Update `host` with your domain
- Configure TLS if needed
- Adjust annotations for your ingress controller

### 3. Storage

The application uses a PersistentVolumeClaim for data storage:
- Default: 10Gi
- Edit `k8s/pvc.yaml` to change size or storage class

### 4. Resources

Default resource limits in `k8s/deployment.yaml`:
- Requests: 256Mi memory, 100m CPU
- Limits: 512Mi memory, 500m CPU

Adjust based on your cluster capacity.

## Accessing the Application

### ClusterIP (Internal)
```bash
kubectl port-forward -n camera-analysis svc/camera-analysis 8000:80
# Then access: http://localhost:8000
```

### LoadBalancer
Change service type in `k8s/service.yaml`:
```yaml
type: LoadBalancer
```

### Ingress
After configuring ingress, access via:
```
http://camera-analysis.yourdomain.com
```

## Managing Configuration

### Initial Setup

1. **Copy config files to PVC:**
   ```bash
   kubectl cp config/targets.yaml camera-analysis-<pod-name>:/app/config/targets.yaml -n camera-analysis
   kubectl cp config/cameras.yaml camera-analysis-<pod-name>:/app/config/cameras.yaml -n camera-analysis
   ```

2. **Or use ConfigMap:**
   ```bash
   kubectl create configmap camera-config \
     --from-file=config/targets.yaml \
     --from-file=config/cameras.yaml \
     -n camera-analysis
   ```

### Updates

Configuration can be updated via:
- Web UI (recommended)
- Manual YAML edits (requires pod restart or volume mount)

## Monitoring

### Check Pod Status
```bash
kubectl get pods -n camera-analysis
```

### View Logs
```bash
kubectl logs -f deployment/camera-analysis -n camera-analysis
```

### Check Service
```bash
kubectl get svc -n camera-analysis
```

## Scaling

To scale the deployment:
```bash
kubectl scale deployment/camera-analysis --replicas=3 -n camera-analysis
```

**Note:** Only one replica should write to the same PVC with ReadWriteOnce access mode. For multiple replicas, consider:
- Using ReadWriteMany storage
- Using a shared database for run history
- Using a file sync solution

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

