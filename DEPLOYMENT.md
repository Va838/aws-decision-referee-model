# AWS Decision Referee - Deployment Guide

## Overview

This guide covers deploying the AWS Decision Referee application in various environments, from local development to production.

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 16+ (for frontend development)
- Git

## Quick Start (Docker)

### 1. Clone and Build

```bash
git clone <repository-url>
cd aws-decision-referee
docker-compose up --build
```

### 2. Access the Application

- Frontend: http://localhost
- API: http://localhost/api/health
- Direct Backend: http://localhost:5000 (development only)

## Local Development Setup

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend Setup

The frontend is static HTML/CSS/JavaScript and can be served directly:

```bash
cd frontend
python -m http.server 8080  # Simple HTTP server
# Or use any static file server
```

## Production Deployment

### Environment Variables

Create a `.env` file for production configuration:

```bash
# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False

# Performance Settings
CACHE_SIZE=2000
CACHE_TTL=7200

# Security Settings
SECRET_KEY=your-secret-key-here

# Logging
LOG_LEVEL=INFO
LOG_FILE=/app/logs/app.log
```

### Docker Production Deployment

1. **Build Production Image**

```bash
docker build -t aws-decision-referee:latest .
```

2. **Run with Docker Compose**

```bash
# Production with Nginx
docker-compose -f docker-compose.yml up -d

# Check status
docker-compose ps
docker-compose logs -f
```

3. **Health Checks**

```bash
# Application health
curl http://localhost/api/health

# Performance metrics
curl http://localhost/api/metrics
```

### Cloud Deployment Options

#### AWS ECS (Recommended)

1. **Create ECS Task Definition**

```json
{
  "family": "aws-decision-referee",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "aws-decision-referee",
      "image": "your-account.dkr.ecr.region.amazonaws.com/aws-decision-referee:latest",
      "portMappings": [
        {
          "containerPort": 5000,
          "protocol": "tcp"
        }
      ],
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:5000/api/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3
      },
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/aws-decision-referee",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

2. **Create ECS Service**

```bash
aws ecs create-service \
  --cluster your-cluster \
  --service-name aws-decision-referee \
  --task-definition aws-decision-referee:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345],securityGroups=[sg-12345],assignPublicIp=ENABLED}"
```

#### AWS Lambda + API Gateway

For serverless deployment, the application can be adapted to run on AWS Lambda:

1. **Install Serverless Framework**

```bash
npm install -g serverless
```

2. **Create serverless.yml**

```yaml
service: aws-decision-referee

provider:
  name: aws
  runtime: python3.11
  region: us-east-1
  timeout: 30
  memorySize: 512

functions:
  api:
    handler: lambda_handler.handler
    events:
      - http:
          path: /{proxy+}
          method: ANY
          cors: true
      - http:
          path: /
          method: ANY
          cors: true

plugins:
  - serverless-python-requirements
  - serverless-wsgi

custom:
  wsgi:
    app: app.app
  pythonRequirements:
    dockerizePip: true
```

#### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: aws-decision-referee
spec:
  replicas: 3
  selector:
    matchLabels:
      app: aws-decision-referee
  template:
    metadata:
      labels:
        app: aws-decision-referee
    spec:
      containers:
      - name: aws-decision-referee
        image: aws-decision-referee:latest
        ports:
        - containerPort: 5000
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: aws-decision-referee-service
spec:
  selector:
    app: aws-decision-referee
  ports:
  - port: 80
    targetPort: 5000
  type: LoadBalancer
```

## Performance Optimization

### Caching Configuration

The application includes built-in caching. Configure for production:

```python
# In production environment
CACHE_SIZE = 2000  # Increase cache size
CACHE_TTL = 7200   # 2 hour cache TTL
```

### Database Optimization

For high-traffic deployments, consider:

1. **Redis for Caching**

```yaml
# Add to docker-compose.yml
redis:
  image: redis:alpine
  ports:
    - "6379:6379"
  volumes:
    - redis_data:/data
```

2. **CDN for Static Assets**

Configure CloudFront or similar CDN for frontend assets.

### Monitoring and Logging

#### Application Metrics

The application exposes metrics at `/api/metrics`:

```json
{
  "cache_hit_rate": 0.85,
  "average_response_time": 0.045,
  "total_requests": 1250,
  "error_rate": 0.002
}
```

#### Health Checks

Health check endpoint at `/api/health`:

```json
{
  "status": "healthy",
  "components": {
    "decision_engine": "healthy",
    "performance_optimizer": "healthy"
  },
  "performance": {
    "cache_hit_rate": 0.85,
    "avg_response_time": 0.045
  }
}
```

#### Logging Configuration

```python
# Production logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/app.log'),
        logging.StreamHandler()
    ]
)
```

## Security Considerations

### HTTPS Configuration

For production, enable HTTPS in nginx.conf:

1. Obtain SSL certificates (Let's Encrypt recommended)
2. Uncomment HTTPS server block in nginx.conf
3. Update certificate paths

### Security Headers

The application includes security headers:

- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff
- X-XSS-Protection: 1; mode=block

### Rate Limiting

Nginx configuration includes rate limiting:

- API endpoints: 10 requests/second
- Static assets: 30 requests/second

## Troubleshooting

### Common Issues

1. **Port Conflicts**
   ```bash
   # Check port usage
   netstat -tulpn | grep :5000
   
   # Use different port
   docker-compose up -p 8080:5000
   ```

2. **Memory Issues**
   ```bash
   # Monitor memory usage
   docker stats
   
   # Increase memory limits in docker-compose.yml
   ```

3. **Performance Issues**
   ```bash
   # Check application metrics
   curl http://localhost/api/metrics
   
   # Run performance validation
   cd backend && python validate_performance.py
   ```

### Log Analysis

```bash
# Application logs
docker-compose logs -f aws-decision-referee

# Nginx logs
docker-compose logs -f nginx

# Performance logs
tail -f logs/performance.log
```

## Scaling

### Horizontal Scaling

1. **Load Balancer Configuration**

Update nginx upstream configuration:

```nginx
upstream backend {
    server aws-decision-referee-1:5000;
    server aws-decision-referee-2:5000;
    server aws-decision-referee-3:5000;
}
```

2. **Auto Scaling (AWS)**

```json
{
  "AutoScalingGroupName": "aws-decision-referee-asg",
  "MinSize": 2,
  "MaxSize": 10,
  "DesiredCapacity": 3,
  "TargetGroupARNs": ["arn:aws:elasticloadbalancing:..."],
  "HealthCheckType": "ELB",
  "HealthCheckGracePeriod": 300
}
```

### Vertical Scaling

Adjust resource limits based on load:

```yaml
# docker-compose.yml
services:
  aws-decision-referee:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 2G
        reservations:
          cpus: '1.0'
          memory: 1G
```

## Backup and Recovery

### Data Backup

The application is stateless, but consider backing up:

1. Configuration files
2. SSL certificates
3. Log files (if needed for compliance)

### Disaster Recovery

1. **Multi-Region Deployment**
2. **Database Replication** (if using external database)
3. **Automated Failover**

## Maintenance

### Updates

1. **Rolling Updates**

```bash
# Build new image
docker build -t aws-decision-referee:v2.0 .

# Update service
docker service update --image aws-decision-referee:v2.0 aws-decision-referee
```

2. **Health Monitoring**

Set up monitoring for:
- Response times
- Error rates
- Cache hit rates
- Memory usage

### Performance Validation

Run regular performance tests:

```bash
cd backend
python validate_performance.py
```

Expected results:
- Response time < 100ms
- Success rate > 99%
- Cache hit rate > 80%
- Memory usage < 500MB

## Support

For deployment issues:

1. Check application logs
2. Verify health endpoints
3. Run performance validation
4. Review configuration files

## Version History

- v1.0: Initial release
- v1.1: Performance optimizations
- v1.2: Enhanced caching and monitoring