# Deployment Guide

## Overview

This guide covers deploying the UPF Digital Twin in various environments, from local development to production cloud deployments.

## Table of Contents

1. [Deployment Options](#deployment-options)
2. [Local Deployment](#local-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Production Considerations](#production-considerations)
6. [Monitoring & Logging](#monitoring--logging)
7. [Troubleshooting](#troubleshooting)

---

## Deployment Options

### Option 1: Local Development
- Quick setup for development and testing
- Uses local Python environment
- Best for:  Development, experimentation

### Option 2: Docker Container
- Containerized deployment
- Consistent environment across platforms
- Best for: Testing, staging, single-server deployment

### Option 3: Kubernetes
- Orchestrated containerized deployment
- Auto-scaling and high availability
- Best for: Production, large-scale deployment

### Option 4: Cloud Platforms
- AWS, Azure, Google Cloud
- Managed services and infrastructure
- Best for: Production with cloud infrastructure

---

## Local Deployment

### Prerequisites

- Python 3.8+
- 4GB+ RAM
- 2GB+ disk space

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/upf-digital-twin.git
cd upf-digital-twin

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -e . 
```

### Configuration

```bash
# Copy example configuration
cp config/config.example.yaml config/config.yaml

# Edit configuration
nano config/config.yaml
```

### Running

```bash
# Train surrogate models (if needed)
python scripts/train_surrogate_models.py

# Train RL agent (if needed)
python scripts/train_rl_agent.py --algorithm ppo --episodes 1000

# Run simulation
python scripts/run_simulation.py --duration 3600

# Launch dashboard
python scripts/launch_dashboard.py
```

Access dashboard at:  `http://localhost:8501`

---

## Docker Deployment

### Build Docker Image

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . . 
RUN pip install -e .

# Expose ports
EXPOSE 8501 8000

# Default command
CMD ["python", "scripts/launch_dashboard.py"]
```

### Build and Run

```bash
# Build image
docker build -t upf-digital-twin: latest .

# Run container
docker run -p 8501:8501 -p 8000:8000 \
    -v $(pwd)/data:/app/data \
    -v $(pwd)/models:/app/models \
    -v $(pwd)/config:/app/config \
    upf-digital-twin:latest
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  digital-twin:
    build: .
    container_name: upf-twin
    ports:
      - "8501:8501"
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./models:/app/models
      - ./config:/app/config
      - ./logs:/app/logs
    environment:
      - PYTHONUNBUFFERED=1
      - LOG_LEVEL=INFO
    restart: unless-stopped
    networks:
      - twin-network

  influxdb:
    image: influxdb:2.0
    container_name: upf-influxdb
    ports: 
      - "8086:8086"
    volumes:
      - influxdb-data:/var/lib/influxdb2
    environment:
      - DOCKER_INFLUXDB_INIT_MODE=setup
      - DOCKER_INFLUXDB_INIT_USERNAME=admin
      - DOCKER_INFLUXDB_INIT_PASSWORD=adminpassword
      - DOCKER_INFLUXDB_INIT_ORG=upf-twin
      - DOCKER_INFLUXDB_INIT_BUCKET=metrics
    networks:
      - twin-network

  grafana:
    image:  grafana/grafana:latest
    container_name: upf-grafana
    ports: 
      - "3000:3000"
    volumes:
      - grafana-data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./grafana/datasources:/etc/grafana/provisioning/datasources
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_INSTALL_PLUGINS=grafana-clock-panel
    depends_on:
      - influxdb
    networks:
      - twin-network

networks:
  twin-network: 
    driver: bridge

volumes: 
  influxdb-data: 
  grafana-data:
```

Run with Docker Compose:

```bash
docker-compose up -d
```

Access services: 
- Dashboard: `http://localhost:8501`
- API: `http://localhost:8000`
- Grafana: `http://localhost:3000`
- InfluxDB: `http://localhost:8086`

---

## Cloud Deployment

### AWS Deployment

#### EC2 Instance

1. **Launch EC2 Instance**

```bash
# Choose AMI:  Ubuntu 20.04 LTS
# Instance type: t3.medium (2 vCPU, 4GB RAM)
# Storage: 20GB EBS
# Security group: Allow ports 22, 8501, 8000
```

2. **Connect and Setup**

```bash
ssh -i your-key.pem ubuntu@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone repository
git clone https://github.com/yourusername/upf-digital-twin.git
cd upf-digital-twin

# Deploy
docker-compose up -d
```

#### ECS (Elastic Container Service)

1. **Create ECR Repository**

```bash
aws ecr create-repository --repository-name upf-digital-twin
```

2. **Push Image**

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT. dkr.ecr.us-east-1.amazonaws.com

# Tag and push
docker tag upf-digital-twin:latest YOUR_ACCOUNT.dkr.ecr. us-east-1.amazonaws. com/upf-digital-twin:latest
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/upf-digital-twin:latest
```

3. **Create ECS Task Definition**

`task-definition.json`:
```json
{
  "family": "upf-digital-twin",
  "containerDefinitions": [
    {
      "name": "upf-twin",
      "image": "YOUR_ACCOUNT. dkr.ecr.us-east-1.amazonaws.com/upf-digital-twin:latest",
      "memory": 4096,
      "cpu": 2048,
      "essential": true,
      "portMappings": [
        {
          "containerPort": 8501,
          "hostPort": 8501,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "LOG_LEVEL",
          "value": "INFO"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/upf-digital-twin",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ],
  "requiresCompatibilities":  ["FARGATE"],
  "networkMode": "awsvpc",
  "cpu": "2048",
  "memory": "4096"
}
```

4. **Deploy**

```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
aws ecs create-service --cluster your-cluster --service-name upf-twin --task-definition upf-digital-twin --desired-count 1 --launch-type FARGATE
```

### Google Cloud Platform

#### Cloud Run

1. **Build and Push Image**

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build with Cloud Build
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/upf-digital-twin

# Deploy to Cloud Run
gcloud run deploy upf-digital-twin \
    --image gcr.io/YOUR_PROJECT_ID/upf-digital-twin \
    --platform managed \
    --region us-central1 \
    --memory 4Gi \
    --cpu 2 \
    --port 8501 \
    --allow-unauthenticated
```

### Azure

#### Azure Container Instances

```bash
# Login
az login

# Create resource group
az group create --name upf-twin-rg --location eastus

# Create container instance
az container create \
    --resource-group upf-twin-rg \
    --name upf-digital-twin \
    --image upfdigitaltwin. azurecr.io/upf-digital-twin:latest \
    --cpu 2 \
    --memory 4 \
    --ports 8501 8000 \
    --dns-name-label upf-twin \
    --restart-policy Always
```

---

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (minikube, GKE, EKS, AKS)
- kubectl configured
- Helm (optional)

### Deployment Manifests

#### Namespace

`k8s/namespace.yaml`:
```yaml
apiVersion: v1
kind: Namespace
metadata: 
  name: upf-digital-twin
```

#### ConfigMap

`k8s/configmap.yaml`:
```yaml
apiVersion: v1
kind: ConfigMap
metadata: 
  name: upf-twin-config
  namespace: upf-digital-twin
data:
  config.yaml: |
    system:
      name: "UPF Digital Twin"
      log_level: "INFO"
    # ... rest of configuration
```

#### Deployment

`k8s/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind:  Deployment
metadata:
  name: upf-digital-twin
  namespace: upf-digital-twin
spec: 
  replicas: 2
  selector:
    matchLabels:
      app: upf-twin
  template:
    metadata: 
      labels:
        app:  upf-twin
    spec: 
      containers:
      - name: upf-twin
        image: upf-digital-twin:latest
        ports:
        - containerPort:  8501
          name: dashboard
        - containerPort: 8000
          name: api
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits: 
            memory: "4Gi"
            cpu: "2000m"
        volumeMounts:
        - name:  config
          mountPath: /app/config
        - name: models
          mountPath: /app/models
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe: 
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
      volumes:
      - name: config
        configMap:
          name: upf-twin-config
      - name: models
        persistentVolumeClaim:
          claimName: upf-twin-models-pvc
```

#### Service

`k8s/service.yaml`:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: upf-twin-service
  namespace: upf-digital-twin
spec: 
  selector:
    app: upf-twin
  ports: 
  - name: dashboard
    port: 8501
    targetPort: 8501
  - name: api
    port: 8000
    targetPort: 8000
  type: LoadBalancer
```

#### Ingress

`k8s/ingress.yaml`:
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: upf-twin-ingress
  namespace: upf-digital-twin
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls: 
  - hosts:
    - upf-twin.example.com
    secretName: upf-twin-tls
  rules:
  - host: upf-twin.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend: 
          service:
            name:  upf-twin-service
            port:
              number: 8501
      - path: /api
        pathType: Prefix
        backend: 
          service:
            name:  upf-twin-service
            port:
              number: 8000
```

### Deploy to Kubernetes

```bash
# Apply manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml

# Check status
kubectl get pods -n upf-digital-twin
kubectl get svc -n upf-digital-twin

# View logs
kubectl logs -f deployment/upf-digital-twin -n upf-digital-twin

# Scale deployment
kubectl scale deployment upf-digital-twin --replicas=5 -n upf-digital-twin
```

---

## Production Considerations

### Security

1. **Environment Variables**
   - Store secrets in Kubernetes Secrets or AWS Secrets Manager
   - Never commit credentials to repository

2. **Network Security**
   - Use HTTPS/TLS for all external connections
   - Implement API authentication
   - Restrict network access with security groups

3. **Container Security**
   - Use minimal base images
   - Scan images for vulnerabilities
   - Run as non-root user

### Performance

1. **Resource Allocation**
   - Monitor CPU and memory usage
   - Set appropriate resource limits
   - Use autoscaling for variable load

2. **Caching**
   - Cache model predictions
   - Use Redis for distributed caching
   - Implement request caching

3. **Database Optimization**
   - Index time-series data
   - Implement data retention policies
   - Use connection pooling

### High Availability

1. **Redundancy**
   - Multiple replicas (minimum 2-3)
   - Multi-zone deployment
   - Load balancing

2. **Health Checks**
   - Implement liveness probes
   - Implement readiness probes
   - Monitor external dependencies

3. **Backup & Recovery**
   - Regular model backups
   - Data backup strategy
   - Disaster recovery plan

---

## Monitoring & Logging

### Application Monitoring

#### Prometheus Metrics

Add to `src/utils/metrics.py`:

```python
from prometheus_client import Counter, Gauge, Histogram, start_http_server

# Metrics
predictions_counter = Counter('upf_predictions_total', 'Total predictions', ['upf_type'])
power_gauge = Gauge('upf_power_kw', 'Current power consumption', ['upf_type'])
qos_gauge = Gauge('upf_qos_score', 'Current QoS score', ['upf_type'])
latency_histogram = Histogram('upf_prediction_latency_seconds', 'Prediction latency')

# Start metrics server
start_http_server(9090)
```

#### Grafana Dashboard

Create dashboard with panels: 
- Traffic load over time
- Power consumption by UPF
- QoS scores
- Switching frequency
- Prediction latency

### Logging

#### Structured Logging

```python
import structlog

logger = structlog.get_logger()

logger.info(
    "prediction_made",
    upf_type="UPF-A",
    traffic=450. 5,
    power=3.2,
    qos=0.89,
    latency_ms=5. 2
)
```

#### Log Aggregation

- Use ELK Stack (Elasticsearch, Logstash, Kibana)
- Or use cloud services (CloudWatch, Stackdriver)

### Alerting

Example alert rules:

```yaml
groups:
- name: upf_twin_alerts
  rules:
  - alert: HighPowerConsumption
    expr: upf_power_kw > 4. 5
    for: 5m
    annotations:
      summary: "High power consumption detected"
  
  - alert: LowQoS
    expr: upf_qos_score < 0.7
    for: 2m
    annotations:
      summary: "QoS below threshold"
  
  - alert: HighPredictionLatency
    expr:  upf_prediction_latency_seconds > 0.1
    for: 1m
    annotations:
      summary: "Prediction latency high"
```

---

## Troubleshooting

### Common Issues

#### 1. Container Won't Start

```bash
# Check logs
docker logs upf-twin

# Common causes:
# - Missing configuration files
# - Missing model files
# - Port conflicts
```

#### 2. Out of Memory

```bash
# Increase container memory
docker run -m 8g upf-digital-twin: latest

# Or in docker-compose. yml: 
services:
  digital-twin:
    deploy:
      resources:
        limits:
          memory: 8G
```

#### 3. Model Loading Fails

```bash
# Verify model files exist
ls -lh models/

# Check file permissions
chmod 644 models/*. pkl

# Verify model compatibility
python -c "import pickle; pickle.load(open('models/upf_a_power. pkl', 'rb'))"
```

#### 4. Dashboard Not Accessible

```bash
# Check if container is running
docker ps

# Check port mapping
docker port upf-twin

# Check firewall rules
sudo ufw status

# Test locally
curl http://localhost:8501
```

### Debug Mode

Enable debug logging:

```yaml
# config/config.yaml
system:
  log_level: "DEBUG"
```

Run with debug output:

```bash
python scripts/launch_dashboard.py --debug
```

---

## Maintenance

### Updates

```bash
# Pull latest changes
git pull origin main

# Rebuild image
docker-compose build

# Restart services
docker-compose down
docker-compose up -d
```

### Backup

```bash
# Backup models
tar -czf models_backup_$(date +%Y%m%d).tar.gz models/

# Backup data
tar -czf data_backup_$(date +%Y%m%d).tar.gz data/

# Backup configuration
tar -czf config_backup_$(date +%Y%m%d).tar.gz config/
```

### Scaling

#### Horizontal Scaling

```bash
# Docker Compose
docker-compose up -d --scale digital-twin=3

# Kubernetes
kubectl scale deployment upf-digital-twin --replicas=5
```

#### Vertical Scaling

Update resource limits and restart. 

---

**Last Updated**:  January 2026