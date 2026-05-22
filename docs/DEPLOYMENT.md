# 🚀 Deployment Guide

## Prerequisites

- Domain name with DNS control
- VPS or cloud VM: minimum 4 vCPU, 16GB RAM, 50GB SSD
- Docker + Docker Compose installed
- SSL certificate (Let's Encrypt recommended)

> **RAM note:** Ollama with `llama3` requires ~8GB. The rest of the stack needs ~4GB. Total: **16GB minimum**, **32GB recommended**.

---

## Option 1: Single-Server Docker Compose (Recommended)

### 1. Server Setup

```bash
sudo apt update && sudo apt upgrade -y
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
sudo apt install docker-compose-plugin

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3
ollama pull nomic-embed-text
ollama pull mistral
```

### 2. Clone and Configure

```bash
git clone https://github.com/your-org/ai-resume-platform.git
cd ai-resume-platform
cp .env.example .env.prod
nano .env.prod
```

Required values in `.env.prod`:
```env
APP_ENV=production
APP_SECRET_KEY=<openssl rand -hex 32>
APP_DEBUG=false
APP_CORS_ORIGINS=https://yourdomain.com
DATABASE_URL=postgresql://resumeuser:STRONGPASSWORD@postgres:5432/resume_platform
REDIS_URL=redis://redis:6379/0
JWT_SECRET_KEY=<openssl rand -hex 64>
OLLAMA_BASE_URL=http://host.docker.internal:11434
POSTGRES_PASSWORD=STRONGPASSWORD
REDIS_PASSWORD=STRONGREDISPASSWORD
```

### 3. SSL with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Update `nginx/nginx.conf` with your domain name.

### 4. Deploy

```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build
./scripts/migrate_prod.sh
curl https://yourdomain.com/health
```

---

## Option 2: AWS EC2 + RDS + ElastiCache

**Recommended instance types:**
- App server: `m5.2xlarge` (8 vCPU, 32GB RAM) — for Ollama + app stack
- Database: RDS `db.t3.medium` PostgreSQL 15
- Cache: ElastiCache `cache.t3.micro` Redis 7

**Steps:**
1. Launch EC2 with above spec, attach Elastic IP
2. Create RDS PostgreSQL (enable Multi-AZ for HA)
3. Create ElastiCache Redis cluster
4. Update `.env.prod` with RDS/ElastiCache endpoints
5. Configure Security Groups: 80/443 from internet, 8000/5432/6379 internally only
6. Set up ALB for SSL termination
7. Follow steps 1–4 from Option 1 (skip Nginx SSL — ALB handles it)

---

## Monitoring

### Health Checks

```bash
curl https://yourdomain.com/health
curl https://yourdomain.com/health/detailed
```

### Logs

```bash
docker compose -f docker-compose.prod.yml logs -f backend
docker compose -f docker-compose.prod.yml logs -f celery_worker
```

### Recommended Stack

- **Metrics**: Prometheus + Grafana
- **Logs**: Loki or ELK
- **Uptime**: UptimeRobot (free)
- **Errors**: Sentry (`SENTRY_DSN` env var)

---

## Backups

### PostgreSQL (daily cron)

```bash
# Add to crontab -e
0 2 * * * docker exec postgres pg_dump -U resumeuser resume_platform | gzip > /backups/db_$(date +%Y%m%d).sql.gz
find /backups -name "db_*.sql.gz" -mtime +30 -delete
```

### ChromaDB

```bash
docker run --rm -v chroma_data:/data -v /backups:/backup alpine \
  tar czf /backup/chroma_$(date +%Y%m%d).tar.gz /data
```

---

## Updating

```bash
git pull origin main
docker compose -f docker-compose.prod.yml build backend frontend
docker compose -f docker-compose.prod.yml up -d --no-deps backend frontend
./scripts/migrate_prod.sh
```

---

## Troubleshooting

**Ollama not reachable from Docker (Linux):**
```env
OLLAMA_BASE_URL=http://172.17.0.1:11434
```
Or run Ollama with `OLLAMA_HOST=0.0.0.0`.

**Out of memory during LLM inference:**
```env
OLLAMA_PRIMARY_MODEL=mistral
OLLAMA_FAST_MODEL=phi3
```

**Celery tasks stuck in PENDING:**
```bash
docker compose logs celery_worker
docker compose exec celery_worker celery -A app.worker inspect active
```

**Database connection pool exhausted:**
```env
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=40
```
