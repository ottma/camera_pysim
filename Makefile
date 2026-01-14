.PHONY: build push deploy test clean

# Docker image name
IMAGE_NAME ?= camera-analysis
IMAGE_TAG ?= latest
REGISTRY ?= your-registry

# Build Docker image
build:
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .
	docker tag $(IMAGE_NAME):$(IMAGE_TAG) $(REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)

# Build for multiple architectures
build-multi:
	docker buildx build --platform linux/amd64,linux/arm64 \
		-t $(REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG) \
		-t $(REGISTRY)/$(IMAGE_NAME):latest \
		--push .

# Push to registry
push:
	docker push $(REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG)

# Deploy to Kubernetes
deploy:
	kubectl apply -k k8s/

# Deploy with custom image
deploy-image:
	kubectl set image deployment/camera-analysis \
		camera-analysis=$(REGISTRY)/$(IMAGE_NAME):$(IMAGE_TAG) \
		-n camera-analysis

# Test locally with docker-compose
test:
	docker-compose up --build

# Clean up local resources
clean:
	docker-compose down
	docker rmi $(IMAGE_NAME):$(IMAGE_TAG) || true

# View logs
logs:
	kubectl logs -f deployment/camera-analysis -n camera-analysis

# Port forward
port-forward:
	kubectl port-forward -n camera-analysis svc/camera-analysis 8000:80

