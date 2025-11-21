# Deployment Guide

This guide covers deploying the AI Agents SaaS Platform to production environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Production Deployment](#production-deployment)
4. [Cloud Providers](#cloud-providers)
5. [Security](#security)
6. [Monitoring](#monitoring)
7. [Backup and Recovery](#backup-and-recovery)

## Prerequisites

- Docker and Docker Compose
- Domain name (for production)
- SSL certificate (Let's Encrypt recommended)
- PostgreSQL database (managed or self-hosted)
- Redis instance (managed or self-hosted)

## Local Development

### Using Docker Compose

1. Clone and setup:
```bash
git clone <repository-url>
cd saas-platform
cp backend/.env.example backend/.env
```

2. Start services:
```bash
docker-compose up -d
```

3. Seed database:
```bash
docker-compose exec backend python -m app.db.seed_data
```

4. Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/api/docs

### Without Docker

#### Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://..."
export REDIS_URL="redis://localhost:6379/0"
export SECRET_KEY="your-secret-key"

# Run migrations
python -m app.db.seed_data

# Start API server
uvicorn app.main:app --reload

# Start Celery worker (separate terminal)
celery -A app.tasks.celery_app worker --loglevel=info
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
REACT_APP_API_URL=http://localhost:8000 npm start
```

## Production Deployment

### Option 1: Docker Compose (Simple)

1. **Prepare Production Environment File**

```bash
# backend/.env
DEBUG=false
SECRET_KEY=<generate-strong-secret-key>
DATABASE_URL=postgresql+asyncpg://user:pass@db-host:5432/dbname
REDIS_URL=redis://redis-host:6379/0
CELERY_BROKER_URL=redis://redis-host:6379/1
CELERY_RESULT_BACKEND=redis://redis-host:6379/2
CORS_ORIGINS=["https://yourdomain.com"]
OPENAI_API_KEY=<your-key>
```

2. **Update Docker Compose for Production**

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - SECRET_KEY=${SECRET_KEY}
      - DEBUG=false
    restart: always

  celery_worker:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: celery -A app.tasks.celery_app worker --loglevel=info --concurrency=4
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - SECRET_KEY=${SECRET_KEY}
    restart: always

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    environment:
      - REACT_APP_API_URL=https://api.yourdomain.com
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - backend
      - frontend
    restart: always
```

3. **Create Production Dockerfile for Frontend**

`frontend/Dockerfile.prod`:

```dockerfile
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

4. **Configure Nginx**

`nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:80;
    }

    server {
        listen 80;
        server_name yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl;
        server_name yourdomain.com;

        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;

        location /api {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
        }
    }
}
```

5. **Deploy**

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Option 2: Kubernetes (Scalable)

See `k8s/` directory for Kubernetes manifests.

### Option 3: Cloud Platform (Managed)

#### AWS

1. **Services Required**:
   - ECS/EKS for containers
   - RDS PostgreSQL
   - ElastiCache Redis
   - ALB for load balancing
   - Route 53 for DNS
   - CloudWatch for monitoring

2. **Deploy Backend to ECS**:
```bash
# Build and push Docker image
docker build -t backend:latest ./backend
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/backend:latest

# Create ECS task definition and service
aws ecs create-service --cluster <cluster> --service-name backend --task-definition backend --desired-count 2
```

3. **Deploy Frontend to S3 + CloudFront**:
```bash
cd frontend
npm run build
aws s3 sync build/ s3://your-bucket/
aws cloudfront create-invalidation --distribution-id <id> --paths "/*"
```

#### Google Cloud Platform

1. **Services Required**:
   - Cloud Run or GKE
   - Cloud SQL (PostgreSQL)
   - Memorystore (Redis)
   - Cloud Load Balancing
   - Cloud DNS

2. **Deploy to Cloud Run**:
```bash
# Backend
gcloud builds submit --tag gcr.io/PROJECT_ID/backend ./backend
gcloud run deploy backend --image gcr.io/PROJECT_ID/backend --platform managed

# Frontend
gcloud builds submit --tag gcr.io/PROJECT_ID/frontend ./frontend
gcloud run deploy frontend --image gcr.io/PROJECT_ID/frontend --platform managed
```

#### DigitalOcean

1. **Use App Platform**:
   - Connect GitHub repository
   - Configure build settings
   - Add managed PostgreSQL and Redis
   - Deploy

2. **Or use Droplets + Docker**:
```bash
# SSH into droplet
ssh root@your-droplet-ip

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Clone and deploy
git clone <repo>
cd saas-platform
docker-compose -f docker-compose.prod.yml up -d
```

## Security

### 1. Generate Strong Secret Key

```python
import secrets
print(secrets.token_urlsafe(32))
```

### 2. Enable HTTPS

Use Let's Encrypt:

```bash
# Install certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renew
sudo certbot renew --dry-run
```

### 3. Environment Variables

Never commit sensitive data. Use:
- `.env` files (gitignored)
- Cloud provider secrets management
- HashiCorp Vault

### 4. Database Security

- Use strong passwords
- Enable SSL connections
- Restrict network access
- Regular backups

### 5. API Rate Limiting

Add to FastAPI:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/api/v1/agents")
@limiter.limit("100/minute")
async def list_agents():
    ...
```

## Monitoring

### 1. Application Monitoring

Add Prometheus metrics:

```python
from prometheus_client import Counter, Histogram

request_count = Counter('http_requests_total', 'Total HTTP requests')
request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')
```

### 2. Log Aggregation

Use ELK Stack or cloud solutions:
- AWS CloudWatch
- Google Cloud Logging
- Datadog
- Sentry

### 3. Health Checks

Already implemented at `/health`:

```bash
curl http://localhost:8000/health
```

### 4. Uptime Monitoring

Use:
- UptimeRobot
- Pingdom
- StatusCake

## Backup and Recovery

### Database Backups

#### Automated Backups (PostgreSQL)

```bash
# Create backup
pg_dump -U postgres agents_saas > backup_$(date +%Y%m%d).sql

# Restore backup
psql -U postgres agents_saas < backup_20240101.sql
```

#### Automated Script

```bash
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/backup_$DATE.sql"

pg_dump -U postgres agents_saas > $BACKUP_FILE
gzip $BACKUP_FILE

# Keep only last 30 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete
```

### Redis Persistence

Configure in `docker-compose.yml`:

```yaml
redis:
  command: redis-server --appendonly yes
  volumes:
    - redis_data:/data
```

## Scaling

### Horizontal Scaling

#### Backend (Stateless)

```bash
# Docker Compose
docker-compose up -d --scale backend=3

# Kubernetes
kubectl scale deployment backend --replicas=5
```

#### Celery Workers

```bash
# Add more workers
docker-compose up -d --scale celery_worker=5
```

### Vertical Scaling

Update resources in `docker-compose.yml`:

```yaml
backend:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 4G
```

### Database Scaling

- Enable read replicas
- Use connection pooling (PgBouncer)
- Implement caching (Redis)

## Maintenance

### Zero-Downtime Deployments

1. Use rolling updates
2. Implement health checks
3. Use blue-green deployments

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Troubleshooting

### Check Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Check Resource Usage

```bash
docker stats
```

### Debug Container

```bash
docker-compose exec backend /bin/bash
```

## Performance Optimization

1. Enable response caching
2. Use CDN for static assets
3. Optimize database queries
4. Implement pagination
5. Use async operations
6. Enable compression (gzip)

## Support

For deployment issues:
- Check logs: `docker-compose logs`
- Review health endpoint: `/health`
- Check API docs: `/api/docs`
- Open GitHub issue

## Checklist

Before going to production:

- [ ] Strong SECRET_KEY set
- [ ] DEBUG=false
- [ ] HTTPS enabled
- [ ] Database backups configured
- [ ] Monitoring setup
- [ ] Error tracking (Sentry)
- [ ] Rate limiting enabled
- [ ] CORS configured correctly
- [ ] Environment variables secured
- [ ] Health checks working
- [ ] Load testing completed
- [ ] Documentation updated
- [ ] Team trained on deployment process
