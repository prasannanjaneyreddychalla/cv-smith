# Deployment Guide

## Table of Contents

- [Overview](#overview)
- [Deployment Options](#deployment-options)
- [Production Considerations](#production-considerations)
- [Docker Deployment](#docker-deployment-optional)
- [Environment-Specific Configuration](#environment-specific-configuration)
- [Security Best Practices](#security-best-practices)
- [Backup and Recovery](#backup-and-recovery)
- [Continuous Integration and Deployment](#continuous-integration-and-deployment-cicd)
- [Monitoring and Logging](#monitoring-and-logging)
- [Troubleshooting](#troubleshooting)
- [Deployment Checklist](#deployment-checklist)
- [Quick Reference](#quick-reference)

---

## Overview

The AI CV Builder is designed primarily for **local development and personal use**. However, this guide provides comprehensive instructions for deploying the application to production environments if needed.

### Architecture Summary

- **Backend**: Python FastAPI application (port 8000)
- **Frontend**: React SPA built with Vite (served via static hosting or reverse proxy)
- **Dependencies**: Chrome/Chromium for web scraping, Git for GitHub integration
- **Storage**: Local filesystem for runtime state and CV archives
- **External Services**: AI providers (OpenAI/Anthropic/Ollama), GitHub API, LangSmith (optional)

### Deployment Characteristics

- **Stateful**: Maintains runtime session files on disk
- **Single-User**: Designed for individual use (no multi-tenancy)
- **Resource Requirements**: Moderate (depends on AI provider choice)
- **Network Requirements**: Outbound HTTPS to AI providers and GitHub

### Prerequisites

Before deploying, ensure you have:
- ✅ Reviewed the [README.md](README.md) for installation instructions
- ✅ Reviewed the [.env.example](.env.example) for all configuration options
- ✅ Obtained necessary API keys (OpenAI/Anthropic or Ollama installed)
- ✅ Created a GitHub repository and personal access token
- ✅ (Optional) Linked GitHub repository to Overleaf project
- ✅ (Optional) Obtained LangSmith API key for observability

### Quick Start for Production Deployment

For a rapid production deployment on a VPS:

```bash
# 1. Provision server (Ubuntu 22.04 LTS, 2GB RAM, 2 vCPU)
# 2. SSH into server
ssh user@your-server-ip

# 3. Clone repository
git clone https://github.com/yourusername/cv_builder.git /opt/cv_builder
cd /opt/cv_builder

# 4. Run setup script
chmod +x setup.sh
./setup.sh

# 5. Configure environment
cp .env.example .env
nano .env  # Fill in your API keys and GitHub token

# 6. Set up systemd service (see Production Considerations section)
# 7. Set up Nginx reverse proxy (see Production Considerations section)
# 8. Obtain SSL certificate (see Production Considerations section)

# 9. Start services
sudo systemctl start cv-builder
sudo systemctl start nginx

# 10. Verify deployment
curl http://localhost:8000/health
```

For detailed instructions, see the sections below.

---

## Deployment Options

### Option 1: Local Development (Recommended)

**Best for**: Personal use, development, testing

**Pros**:
- Simple setup
- Full control over environment
- No hosting costs
- Direct Chrome profile access for scraping

**Cons**:
- Not accessible remotely
- Requires local machine to be running

**Setup**: Follow the [README.md](README.md) installation instructions.


### Option 2: VPS/Cloud VM Deployment

**Best for**: Remote access, always-on availability, team use

**Pros**:
- Accessible from anywhere
- Always available
- Can serve multiple users (with modifications)

**Cons**:
- Hosting costs ($5-20/month)
- Requires server management
- Chrome scraping may need headless configuration

**Recommended Providers**:
- **DigitalOcean Droplets**: $6/month (1GB RAM, 1 vCPU)
- **AWS EC2 t3.small**: ~$15/month (2GB RAM, 2 vCPU)
- **Linode**: $5/month (1GB RAM, 1 vCPU)
- **Hetzner Cloud**: €4.5/month (2GB RAM, 1 vCPU)

**Minimum Requirements**:
- 2GB RAM (4GB recommended)
- 2 vCPU cores
- 20GB storage
- Ubuntu 22.04 LTS or similar

### Option 3: Docker Deployment

**Best for**: Containerized environments, reproducible deployments

**Pros**:
- Consistent environment
- Easy to deploy and scale
- Portable across platforms

**Cons**:
- Additional complexity
- Chrome in Docker requires special configuration

**See**: [Docker Deployment](#docker-deployment-optional) section below.

### Option 4: Platform-as-a-Service (PaaS)

**Best for**: Minimal server management, quick deployment

**Challenges**:
- Chrome/Playwright may not work on all platforms
- Filesystem persistence required for runtime state
- Environment variable management

**Potential Platforms**:
- **Render**: Supports Docker, persistent disks
- **Railway**: Supports Docker, volume mounts
- **Fly.io**: Supports Docker, volume storage


---

## Production Considerations

### 1. Environment Variables and Secrets Management

**Development**:
```bash
# .env file in project root (gitignored)
OPENAI_API_KEY=sk-proj-...
GITHUB_TOKEN=ghp_...
```

**Production Options**:

#### Option A: Environment Variables (Recommended)
```bash
# Set in shell profile or systemd service
export OPENAI_API_KEY="sk-proj-..."
export GITHUB_TOKEN="ghp_..."
export GITHUB_REPO_URL="https://github.com/user/repo"
```

#### Option B: Secrets Management Service
- **AWS Secrets Manager**: For AWS deployments
- **HashiCorp Vault**: For enterprise environments
- **Docker Secrets**: For Docker Swarm deployments

#### Option C: .env File with Restricted Permissions
```bash
# Create .env file
touch /opt/cv_builder/.env
chmod 600 /opt/cv_builder/.env  # Owner read/write only
chown cvbuilder:cvbuilder /opt/cv_builder/.env

# Edit with secrets
nano /opt/cv_builder/.env
```

**Security Rules**:
- ✅ Never commit `.env` to version control
- ✅ Use environment-specific `.env` files (`.env.production`, `.env.staging`)
- ✅ Rotate API keys and tokens regularly (every 90 days)
- ✅ Use minimal permission scopes (GitHub: `repo` only)
- ❌ Never log or display API keys in application output
- ❌ Never include secrets in error messages or traces


### 2. Reverse Proxy and HTTPS

**Why**: Secure communication, single entry point, SSL termination

#### Nginx Configuration

```nginx
# /etc/nginx/sites-available/cv-builder
server {
    listen 80;
    server_name cv-builder.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name cv-builder.yourdomain.com;
    
    # SSL certificates (use Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/cv-builder.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/cv-builder.yourdomain.com/privkey.pem;
    
    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Frontend (static files)
    location / {
        root /opt/cv_builder/frontend/dist;
        try_files $uri $uri/ /index.html;
        
        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
    }
    
    # Backend API
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # Timeouts for long-running AI requests
        proxy_connect_timeout 90s;
        proxy_send_timeout 90s;
        proxy_read_timeout 90s;
    }
    
    # WebSocket support (if needed for future features)
    location /ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**Enable and restart Nginx**:
```bash
sudo ln -s /etc/nginx/sites-available/cv-builder /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl restart nginx
```


#### Let's Encrypt SSL Certificate

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d cv-builder.yourdomain.com

# Auto-renewal (certbot sets up cron job automatically)
sudo certbot renew --dry-run  # Test renewal
```

### 3. Process Management

**Use systemd to manage the backend as a service**:

```ini
# /etc/systemd/system/cv-builder.service
[Unit]
Description=AI CV Builder Backend
After=network.target

[Service]
Type=simple
User=cvbuilder
Group=cvbuilder
WorkingDirectory=/opt/cv_builder/backend
Environment="PATH=/opt/cv_builder/backend/venv/bin"
EnvironmentFile=/opt/cv_builder/.env
ExecStart=/opt/cv_builder/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=10

# Security hardening
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/cv_builder/runtime /opt/cv_builder/output

[Install]
WantedBy=multi-user.target
```

**Enable and start the service**:
```bash
sudo systemctl daemon-reload
sudo systemctl enable cv-builder
sudo systemctl start cv-builder
sudo systemctl status cv-builder
```

**Service management commands**:
```bash
sudo systemctl stop cv-builder      # Stop service
sudo systemctl restart cv-builder   # Restart service
sudo systemctl status cv-builder    # Check status
sudo journalctl -u cv-builder -f    # View logs (follow)
```


### 4. Scaling Considerations

**Single-User Application**:
- Current design: One active session at a time
- No database or session management
- Runtime state stored in local files

**Multi-User Modifications** (if needed):
1. **Session Management**: Implement user authentication and session isolation
2. **Database**: Store sessions in PostgreSQL or Redis instead of files
3. **File Storage**: Use S3 or similar for CV archives
4. **Load Balancing**: Multiple backend instances with shared storage
5. **Rate Limiting**: Protect AI provider API quotas

**Current Limitations**:
- No user authentication
- No concurrent session support
- Local filesystem dependency
- Single-instance design

**Future Scalability Options**:

If you need to scale beyond single-user:

1. **Add User Authentication**:
   - Implement JWT-based authentication
   - Use FastAPI's security utilities
   - Store user sessions in Redis or PostgreSQL

2. **Implement Multi-Tenancy**:
   - Isolate sessions by user ID
   - Store runtime state in database instead of files
   - Use S3 or similar for CV archives

3. **Load Balancing** (for high availability):
   ```nginx
   # Nginx load balancer configuration
   upstream cv_builder_backend {
       least_conn;  # Use least connections algorithm
       server 127.0.0.1:8000 weight=1;
       server 127.0.0.1:8001 weight=1;
       server 127.0.0.1:8002 weight=1;
   }
   
   server {
       listen 443 ssl http2;
       server_name cv-builder.yourdomain.com;
       
       location /api {
           proxy_pass http://cv_builder_backend;
           # ... other proxy settings
       }
   }
   ```

4. **Shared Storage**:
   - Use NFS or cloud storage (S3, Azure Blob) for runtime and output directories
   - Ensure all backend instances can access shared storage
   - Implement file locking for concurrent access

5. **Session Management**:
   - Use Redis for session storage
   - Implement sticky sessions in load balancer
   - Or use stateless JWT tokens

6. **Database Integration**:
   - PostgreSQL for user data and session state
   - Redis for caching and real-time data
   - S3 for CV archives and large files

### 5. Resource Requirements

**Minimum Production Specs**:
- **CPU**: 2 cores
- **RAM**: 2GB (4GB recommended)
- **Storage**: 20GB (grows with CV archives)
- **Network**: 10 Mbps upload/download

**Resource Usage**:
- **Backend**: ~200-500MB RAM (idle), ~500MB-1GB (during CV generation)
- **Frontend**: Static files (~5MB)
- **Chrome/Playwright**: ~200-400MB RAM per scraping session
- **Ollama** (if used): 4-8GB RAM depending on model

**Disk Space**:
- Application: ~500MB
- Python dependencies: ~1GB
- Playwright browsers: ~500MB
- CV archives: ~1KB per CV (grows over time)
- Logs: ~10-100MB (with rotation)

### 6. Cost Estimation

**Monthly Operating Costs** (approximate):

#### Option 1: Local Development
- **Cost**: $0/month
- **Pros**: No hosting costs, full control
- **Cons**: Not accessible remotely

#### Option 2: VPS Deployment
- **DigitalOcean Droplet** (2GB RAM, 1 vCPU): $12/month
- **AWS EC2 t3.small** (2GB RAM, 2 vCPU): ~$15/month
- **Linode** (2GB RAM, 1 vCPU): $12/month
- **Hetzner Cloud** (2GB RAM, 1 vCPU): €4.5/month (~$5)
- **Total**: $5-15/month + AI provider costs

#### Option 3: Docker on Cloud
- **Render** (Starter): $7/month
- **Railway** (Starter): $5/month
- **Fly.io** (Shared CPU): ~$5-10/month
- **Total**: $5-10/month + AI provider costs

#### AI Provider Costs (variable)
- **OpenAI GPT-4o**: ~$0.005 per CV generation (input) + $0.015 per CV (output) ≈ $0.02/CV
- **OpenAI GPT-4o-mini**: ~$0.0001 per CV generation ≈ $0.001/CV
- **Anthropic Claude 3.5 Sonnet**: ~$0.003 per CV generation + $0.015 per CV ≈ $0.018/CV
- **Anthropic Claude 3 Haiku**: ~$0.00025 per CV generation + $0.00125 per CV ≈ $0.0015/CV
- **Ollama (local)**: $0 (uses your hardware)

**Example Monthly Cost** (50 CVs/month):
- VPS: $12/month
- GPT-4o-mini: 50 × $0.001 = $0.05/month
- **Total**: ~$12/month

**Cost Optimization Tips**:
1. Use cheaper models (GPT-4o-mini, Claude Haiku) for development
2. Use Ollama for free local inference (if you have capable hardware)
3. Choose cheaper VPS providers (Hetzner, Linode)
4. Use spot instances on AWS/GCP for non-critical deployments
5. Implement caching to reduce redundant AI calls
6. Monitor API usage to avoid unexpected costs

---

## Docker Deployment (Optional)

### Dockerfile for Backend

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium
RUN playwright install-deps

# Copy application code
COPY . .

# Create runtime and output directories
RUN mkdir -p /app/runtime /app/output/cvs

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```


### Dockerfile for Frontend

Create `frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine AS builder

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build application
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files to nginx
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

Create `frontend/nginx.conf`:

```nginx
server {
    listen 80;
    server_name localhost;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # Frontend routes
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Proxy API requests to backend
    location /api {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```


### Docker Compose Configuration

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: cv-builder-backend
    ports:
      - "8000:8000"
    environment:
      # AI Provider Configuration
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - CUSTOM_API_BASE_URL=${CUSTOM_API_BASE_URL}
      - CUSTOM_API_KEY=${CUSTOM_API_KEY}
      
      # GitHub Configuration
      - GITHUB_TOKEN=${GITHUB_TOKEN}
      - GITHUB_REPO_URL=${GITHUB_REPO_URL}
      - GITHUB_BRANCH=${GITHUB_BRANCH:-main}
      
      # LangSmith Configuration
      - LANGCHAIN_TRACING_V2=${LANGCHAIN_TRACING_V2:-false}
      - LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY}
      - LANGCHAIN_PROJECT=${LANGCHAIN_PROJECT:-ai-cv-builder}
      
      # File paths
      - RUNTIME_DIR=/app/runtime
      - OUTPUT_DIR=/app/output/cvs
    volumes:
      # Persist runtime and output data
      - ./runtime:/app/runtime
      - ./output:/app/output
      # Mount Chrome profile (optional, for scraping with existing sessions)
      - ~/.config/google-chrome:/home/.config/google-chrome:ro
    restart: unless-stopped
    networks:
      - cv-builder-network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: cv-builder-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped
    networks:
      - cv-builder-network

networks:
  cv-builder-network:
    driver: bridge

volumes:
  runtime-data:
  output-data:
```

### Docker Deployment Commands

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Restart services
docker-compose restart

# Update and redeploy
git pull
docker-compose build
docker-compose up -d
```

### Docker Production Considerations

1. **Chrome in Docker**: Requires `--no-sandbox` flag for Playwright
2. **Volume Persistence**: Ensure runtime and output volumes are backed up
3. **Environment Variables**: Use `.env` file or Docker secrets
4. **Resource Limits**: Set memory and CPU limits in docker-compose.yml
5. **Health Checks**: Add health check endpoints to backend


---

## Environment-Specific Configuration

### Development Environment

**Characteristics**:
- Local machine
- Hot reload enabled
- Debug logging
- No HTTPS required
- Direct file access

**Configuration** (`.env.development`):
```bash
# AI Provider (use cheaper models for testing)
OPENAI_API_KEY=sk-proj-...
# Use gpt-4o-mini for development

# GitHub (use test repository)
GITHUB_TOKEN=ghp_...
GITHUB_REPO_URL=https://github.com/user/cv-test
GITHUB_BRANCH=dev

# LangSmith (enable for debugging)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=ai-cv-builder-dev

# Paths
RUNTIME_DIR=./runtime
OUTPUT_DIR=./output/cvs
```

**Start commands**:
```bash
# Backend with reload
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Frontend with HMR
cd frontend
npm run dev
```

### Staging Environment

**Characteristics**:
- Production-like setup
- Testing before production
- Separate API keys and repositories
- HTTPS enabled
- Monitoring enabled

**Configuration** (`.env.staging`):
```bash
# AI Provider (production keys, but separate quota)
OPENAI_API_KEY=sk-proj-staging-...
ANTHROPIC_API_KEY=sk-ant-staging-...

# GitHub (staging repository)
GITHUB_TOKEN=ghp_staging_...
GITHUB_REPO_URL=https://github.com/user/cv-staging
GITHUB_BRANCH=staging

# LangSmith (separate project)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=ai-cv-builder-staging

# Paths (absolute paths for systemd)
RUNTIME_DIR=/opt/cv_builder_staging/runtime
OUTPUT_DIR=/opt/cv_builder_staging/output/cvs
```

**Deployment**:
```bash
# Deploy to staging server
ssh staging-server
cd /opt/cv_builder_staging
git pull origin staging
sudo systemctl restart cv-builder-staging
```


### Production Environment

**Characteristics**:
- High availability
- HTTPS required
- Production API keys
- Monitoring and alerting
- Regular backups
- Rate limiting

**Configuration** (`.env.production`):
```bash
# AI Provider (production keys with rate limits)
OPENAI_API_KEY=sk-proj-prod-...
ANTHROPIC_API_KEY=sk-ant-prod-...

# GitHub (production repository)
GITHUB_TOKEN=ghp_prod_...
GITHUB_REPO_URL=https://github.com/user/cv-production
GITHUB_BRANCH=main

# LangSmith (production monitoring)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=ai-cv-builder-production

# Paths (absolute paths)
RUNTIME_DIR=/opt/cv_builder/runtime
OUTPUT_DIR=/opt/cv_builder/output/cvs

# Production-specific settings
LOG_LEVEL=INFO
WORKERS=4
```

**Deployment checklist**:
- [ ] SSL certificate configured and valid
- [ ] Firewall rules configured (ports 80, 443 only)
- [ ] Systemd service enabled and running
- [ ] Nginx reverse proxy configured
- [ ] Backup cron jobs configured
- [ ] Monitoring alerts configured
- [ ] API keys rotated and secured
- [ ] Log rotation configured
- [ ] Health check endpoint responding

---

## Security Best Practices

### 1. API Key Management

**Storage**:
```bash
# Use environment variables, not .env files in production
export OPENAI_API_KEY="sk-proj-..."

# Or use secrets management
aws secretsmanager get-secret-value --secret-id cv-builder/openai-key
```

**Rotation Schedule**:
- OpenAI/Anthropic API keys: Every 90 days
- GitHub tokens: Every 90 days
- LangSmith API keys: Every 180 days

**Monitoring**:
- Set up usage alerts in provider dashboards
- Monitor for unusual API usage patterns
- Track failed authentication attempts


### 2. HTTPS and SSL/TLS

**Requirements**:
- ✅ Use HTTPS for all production deployments
- ✅ Use TLS 1.2 or higher
- ✅ Use strong cipher suites
- ✅ Enable HSTS (HTTP Strict Transport Security)
- ✅ Redirect HTTP to HTTPS

**Nginx SSL Configuration**:
```nginx
# Strong SSL configuration
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers 'ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384';
ssl_prefer_server_ciphers on;

# HSTS
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

# Additional security headers
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
```

### 3. CORS Configuration

**Backend CORS settings** (`backend/app/main.py`):
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://cv-builder.yourdomain.com",  # Production frontend
        "http://localhost:5173",  # Development only
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

**Production**: Only allow your production domain
**Development**: Allow localhost for testing

### 4. Rate Limiting

**Nginx rate limiting**:
```nginx
# Define rate limit zone
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/m;

# Apply to API endpoints
location /api {
    limit_req zone=api_limit burst=5 nodelay;
    proxy_pass http://127.0.0.1:8000;
}
```

**Application-level rate limiting** (optional):
```python
# backend/app/main.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/generate")
@limiter.limit("5/minute")
async def generate_cv(request: Request):
    # CV generation endpoint
    pass
```


### 5. File System Security

**Directory Permissions**:
```bash
# Application directory
sudo chown -R cvbuilder:cvbuilder /opt/cv_builder
sudo chmod 755 /opt/cv_builder

# Runtime directory (read/write for application)
sudo chmod 700 /opt/cv_builder/runtime
sudo chown cvbuilder:cvbuilder /opt/cv_builder/runtime

# Output directory (read/write for application)
sudo chmod 755 /opt/cv_builder/output
sudo chown cvbuilder:cvbuilder /opt/cv_builder/output

# .env file (read-only for application user)
sudo chmod 600 /opt/cv_builder/.env
sudo chown cvbuilder:cvbuilder /opt/cv_builder/.env
```

**Systemd Security Hardening**:
```ini
[Service]
# Prevent privilege escalation
NoNewPrivileges=true

# Private /tmp
PrivateTmp=true

# Protect system directories
ProtectSystem=strict
ProtectHome=true

# Only allow writes to specific paths
ReadWritePaths=/opt/cv_builder/runtime /opt/cv_builder/output

# Restrict network access (if needed)
# RestrictAddressFamilies=AF_INET AF_INET6
```

### 6. Input Validation

**Backend validation** (already implemented):
- Job URL format validation
- File size limits (10MB)
- File type validation (.txt, .md, .pdf)
- API key format validation

**Additional recommendations**:
- Sanitize user inputs before AI prompts
- Validate GitHub repository URLs
- Check file content types (not just extensions)
- Limit chat message length

### 7. Dependency Security

**Regular updates**:
```bash
# Update Python dependencies
cd backend
source venv/bin/activate
pip list --outdated
pip install --upgrade <package>

# Update Node.js dependencies
cd frontend
npm outdated
npm update

# Security audit
npm audit
npm audit fix
```

**Automated scanning**:
- Use Dependabot (GitHub) for automated dependency updates
- Run `pip-audit` for Python security vulnerabilities
- Run `npm audit` for Node.js security vulnerabilities


---

## Backup and Recovery

### 1. What to Back Up

**Critical Data**:
- ✅ **CV Archives** (`./output/cvs/`): All generated CVs
- ✅ **Configuration** (`.env`): API keys and settings
- ✅ **Runtime State** (`./runtime/`): Current session (optional)

**Not Critical**:
- ❌ Application code (in Git repository)
- ❌ Dependencies (can be reinstalled)
- ❌ Logs (can be regenerated)

### 2. Backup Strategies

#### Option A: Manual Backup Script

Create `backup.sh`:
```bash
#!/bin/bash

# Configuration
BACKUP_DIR="/backup/cv_builder"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="cv_builder_backup_${DATE}.tar.gz"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup CV archives and configuration
tar -czf "${BACKUP_DIR}/${BACKUP_NAME}" \
    /opt/cv_builder/output/cvs \
    /opt/cv_builder/.env \
    /opt/cv_builder/runtime

# Keep only last 30 days of backups
find "$BACKUP_DIR" -name "cv_builder_backup_*.tar.gz" -mtime +30 -delete

echo "Backup completed: ${BACKUP_DIR}/${BACKUP_NAME}"
```

**Make executable and schedule**:
```bash
chmod +x backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
0 2 * * * /opt/cv_builder/backup.sh >> /var/log/cv_builder_backup.log 2>&1
```

#### Option B: Automated Cloud Backup

**Using rclone (to S3, Google Drive, etc.)**:
```bash
# Install rclone
curl https://rclone.org/install.sh | sudo bash

# Configure remote (interactive)
rclone config

# Backup script with rclone
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="cv_builder_backup_${DATE}.tar.gz"

# Create archive
tar -czf "/tmp/${BACKUP_NAME}" \
    /opt/cv_builder/output/cvs \
    /opt/cv_builder/.env

# Upload to cloud
rclone copy "/tmp/${BACKUP_NAME}" remote:cv-builder-backups/

# Cleanup
rm "/tmp/${BACKUP_NAME}"

# Delete old backups (keep last 30 days)
rclone delete remote:cv-builder-backups/ --min-age 30d
```


#### Option C: Git-Based Backup (for CV archives)

**Initialize Git repository in output directory**:
```bash
cd /opt/cv_builder/output/cvs
git init
git add .
git commit -m "Initial CV archive"

# Add remote (private repository)
git remote add origin https://github.com/user/cv-archive-backup.git
git push -u origin main
```

**Automated commit and push**:
```bash
#!/bin/bash
cd /opt/cv_builder/output/cvs

# Check for changes
if [[ -n $(git status -s) ]]; then
    git add .
    git commit -m "Backup: $(date +%Y-%m-%d)"
    git push origin main
    echo "CV archive backed up to Git"
else
    echo "No changes to backup"
fi
```

### 3. Recovery Procedures

#### Restore from Backup

```bash
# Extract backup
tar -xzf cv_builder_backup_20240115_020000.tar.gz -C /

# Verify files
ls -la /opt/cv_builder/output/cvs
ls -la /opt/cv_builder/.env

# Restart service
sudo systemctl restart cv-builder
```

#### Disaster Recovery Checklist

1. **Provision new server** (if needed)
2. **Install dependencies**:
   ```bash
   sudo apt update
   sudo apt install python3.10 python3.10-venv git nginx
   ```
3. **Clone repository**:
   ```bash
   git clone https://github.com/user/cv_builder.git /opt/cv_builder
   ```
4. **Restore backup**:
   ```bash
   tar -xzf backup.tar.gz -C /opt/cv_builder
   ```
5. **Install Python dependencies**:
   ```bash
   cd /opt/cv_builder/backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```
6. **Configure systemd service** (see Production Considerations)
7. **Configure Nginx** (see Production Considerations)
8. **Start services**:
   ```bash
   sudo systemctl start cv-builder
   sudo systemctl start nginx
   ```
9. **Verify functionality**: Test CV generation end-to-end

### 4. Backup Verification

**Test restore procedure monthly**:
```bash
# Create test restore directory
mkdir -p /tmp/restore_test

# Extract backup
tar -xzf latest_backup.tar.gz -C /tmp/restore_test

# Verify file integrity
diff -r /opt/cv_builder/output/cvs /tmp/restore_test/opt/cv_builder/output/cvs

# Cleanup
rm -rf /tmp/restore_test
```


---

## Continuous Integration and Deployment (CI/CD)

### GitHub Actions Workflow

For automated deployment on code changes, create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches:
      - main
  workflow_dispatch:  # Allow manual trigger

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v3
      
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            cd /opt/cv_builder
            git pull origin main
            
            # Backend updates
            cd backend
            source venv/bin/activate
            pip install -r requirements.txt
            
            # Frontend updates
            cd ../frontend
            npm ci
            npm run build
            
            # Restart services
            sudo systemctl restart cv-builder
            sudo systemctl restart nginx
            
            # Health check
            sleep 5
            curl -f http://localhost:8000/health || exit 1
      
      - name: Notify on failure
        if: failure()
        uses: 8398a7/action-slack@v3
        with:
          status: ${{ job.status }}
          text: 'Deployment failed!'
          webhook_url: ${{ secrets.SLACK_WEBHOOK }}
```

**Required GitHub Secrets**:
- `SERVER_HOST`: Your server IP or domain
- `SERVER_USER`: SSH username
- `SSH_PRIVATE_KEY`: SSH private key for authentication
- `SLACK_WEBHOOK`: (Optional) Slack webhook for notifications

### GitLab CI/CD

For GitLab, create `.gitlab-ci.yml`:

```yaml
stages:
  - test
  - deploy

test:
  stage: test
  image: python:3.10
  script:
    - cd backend
    - pip install -r requirements.txt
    - pytest tests/ || true  # Add tests when available
  only:
    - main
    - merge_requests

deploy_production:
  stage: deploy
  image: alpine:latest
  before_script:
    - apk add --no-cache openssh-client
    - eval $(ssh-agent -s)
    - echo "$SSH_PRIVATE_KEY" | tr -d '\r' | ssh-add -
    - mkdir -p ~/.ssh
    - chmod 700 ~/.ssh
    - ssh-keyscan $SERVER_HOST >> ~/.ssh/known_hosts
  script:
    - ssh $SERVER_USER@$SERVER_HOST "
        cd /opt/cv_builder &&
        git pull origin main &&
        cd backend &&
        source venv/bin/activate &&
        pip install -r requirements.txt &&
        cd ../frontend &&
        npm ci &&
        npm run build &&
        sudo systemctl restart cv-builder &&
        sudo systemctl restart nginx &&
        sleep 5 &&
        curl -f http://localhost:8000/health
      "
  only:
    - main
  when: manual  # Require manual approval for production
```

### Deployment Best Practices

1. **Use staging environment**: Test deployments in staging before production
2. **Implement health checks**: Verify service health after deployment
3. **Enable rollback**: Keep previous version for quick rollback if needed
4. **Monitor deployments**: Set up alerts for deployment failures
5. **Use blue-green deployment**: For zero-downtime deployments (advanced)
6. **Automate database migrations**: If you add a database in the future
7. **Version your deployments**: Tag releases in Git for traceability

### Manual Deployment Script

For manual deployments without CI/CD, create `deploy.sh`:

```bash
#!/bin/bash
set -e  # Exit on error

echo "🚀 Starting deployment..."

# Pull latest code
echo "📥 Pulling latest code..."
git pull origin main

# Update backend
echo "🐍 Updating backend dependencies..."
cd backend
source venv/bin/activate
pip install -r requirements.txt
cd ..

# Update frontend
echo "⚛️  Building frontend..."
cd frontend
npm ci
npm run build
cd ..

# Restart services
echo "🔄 Restarting services..."
sudo systemctl restart cv-builder
sudo systemctl restart nginx

# Health check
echo "🏥 Running health check..."
sleep 5
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Deployment successful!"
else
    echo "❌ Health check failed!"
    exit 1
fi

echo "🎉 Deployment complete!"
```

Make it executable:
```bash
chmod +x deploy.sh
```

---

## Monitoring and Logging

### 1. Application Logging

**Backend logging configuration** (`backend/app/main.py`):
```python
import logging
from logging.handlers import RotatingFileHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(
            '/var/log/cv_builder/app.log',
            maxBytes=10485760,  # 10MB
            backupCount=5
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

**Log rotation with logrotate**:
```bash
# /etc/logrotate.d/cv-builder
/var/log/cv_builder/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 cvbuilder cvbuilder
    sharedscripts
    postrotate
        systemctl reload cv-builder > /dev/null 2>&1 || true
    endscript
}
```

### 2. System Monitoring

**Monitor with systemd**:
```bash
# Check service status
sudo systemctl status cv-builder

# View recent logs
sudo journalctl -u cv-builder -n 100

# Follow logs in real-time
sudo journalctl -u cv-builder -f

# View logs for specific time range
sudo journalctl -u cv-builder --since "2024-01-15 10:00" --until "2024-01-15 11:00"
```

**Resource monitoring**:
```bash
# CPU and memory usage
htop

# Disk usage
df -h
du -sh /opt/cv_builder/*

# Network connections
netstat -tulpn | grep :8000
```


### 3. Health Check Endpoint

**Add to backend** (`backend/app/main.py`):
```python
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with dependency status"""
    checks = {
        "api": "healthy",
        "filesystem": check_filesystem(),
        "ai_provider": check_ai_provider(),
        "github": check_github_connection(),
    }
    
    all_healthy = all(v == "healthy" for v in checks.values())
    
    return {
        "status": "healthy" if all_healthy else "degraded",
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }
```

**Monitor with cron**:
```bash
#!/bin/bash
# /opt/cv_builder/health_check.sh

HEALTH_URL="http://localhost:8000/health"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" "$HEALTH_URL")

if [ "$RESPONSE" != "200" ]; then
    echo "Health check failed: HTTP $RESPONSE"
    # Send alert (email, Slack, etc.)
    echo "CV Builder health check failed" | mail -s "Alert: CV Builder Down" admin@example.com
    
    # Attempt restart
    sudo systemctl restart cv-builder
fi
```

**Add to crontab** (every 5 minutes):
```bash
*/5 * * * * /opt/cv_builder/health_check.sh >> /var/log/cv_builder/health_check.log 2>&1
```

### 4. LangSmith Observability

**Enable LangSmith tracing** (`.env`):
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_PROJECT=ai-cv-builder-production
```

**What LangSmith tracks**:
- ✅ Pipeline execution times
- ✅ AI model latency and token usage
- ✅ Error rates and types
- ✅ Job scraping success/failure
- ✅ CV generation quality metrics
- ✅ Chat refinement iterations

**LangSmith dashboard**: [smith.langchain.com](https://smith.langchain.com)


### 5. Alerting

**Email alerts with sendmail**:
```bash
# Install sendmail
sudo apt install sendmail

# Test email
echo "Test alert" | mail -s "Test" admin@example.com
```

**Slack alerts** (optional):
```python
# backend/app/utils/alerts.py
import httpx

async def send_slack_alert(message: str):
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return
    
    payload = {
        "text": f"🚨 CV Builder Alert: {message}",
        "username": "CV Builder Monitor"
    }
    
    async with httpx.AsyncClient() as client:
        await client.post(webhook_url, json=payload)
```

**Alert triggers**:
- Service down (health check fails)
- High error rate (>10% of requests)
- AI provider API errors
- GitHub push failures
- Disk space low (<10% free)
- High memory usage (>90%)

### 6. Metrics Collection (Optional)

**Prometheus metrics** (advanced):
```python
# backend/app/main.py
from prometheus_client import Counter, Histogram, generate_latest

# Define metrics
cv_generation_counter = Counter('cv_generations_total', 'Total CV generations')
cv_generation_duration = Histogram('cv_generation_duration_seconds', 'CV generation duration')
scraping_errors = Counter('scraping_errors_total', 'Total scraping errors')

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

**Grafana dashboard**: Visualize metrics from Prometheus

---

## Troubleshooting

### Common Production Issues

#### 1. Service Won't Start

**Check logs**:
```bash
sudo journalctl -u cv-builder -n 50
```

**Common causes**:
- Port 8000 already in use
- Missing environment variables
- Python dependencies not installed
- Permissions issues

**Solutions**:
```bash
# Check port usage
sudo lsof -i :8000

# Verify environment
sudo systemctl show cv-builder | grep Environment

# Check permissions
ls -la /opt/cv_builder
```


#### 2. High Memory Usage

**Symptoms**:
- Service crashes with OOM (Out of Memory)
- Slow response times
- System becomes unresponsive

**Diagnosis**:
```bash
# Check memory usage
free -h
ps aux | grep uvicorn

# Check for memory leaks
sudo systemctl status cv-builder
```

**Solutions**:
- Reduce number of workers in systemd service
- Increase server RAM
- Use lighter AI models (gpt-4o-mini, Claude Haiku)
- Implement request queuing
- Restart service periodically (daily cron job)

#### 3. Playwright/Chrome Issues

**Symptoms**:
- Job scraping fails with "Browser not found"
- Chrome crashes during scraping
- Timeout errors

**Solutions**:
```bash
# Reinstall Playwright browsers
cd /opt/cv_builder/backend
source venv/bin/activate
playwright install chromium
playwright install-deps

# Check Chrome dependencies
ldd $(which chromium) | grep "not found"

# Run Chrome with debugging
chromium --version
```

**Docker-specific**:
```dockerfile
# Add to Dockerfile
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
RUN playwright install --with-deps chromium
```

#### 4. GitHub Push Failures

**Symptoms**:
- "Authentication failed" errors
- "Repository not found" errors
- Push hangs indefinitely

**Diagnosis**:
```bash
# Test Git access manually
git clone https://github.com/user/repo /tmp/test
cd /tmp/test
echo "test" > test.txt
git add test.txt
git commit -m "test"
git push
```

**Solutions**:
- Verify GitHub token has `repo` scope
- Check token hasn't expired
- Verify repository URL is correct
- Check network connectivity to GitHub
- Ensure Git is configured correctly


#### 5. AI Provider Errors

**Symptoms**:
- "Rate limit exceeded" errors
- "Invalid API key" errors
- Timeout errors (>60 seconds)

**Solutions**:

**Rate limits**:
```bash
# Check API usage in provider dashboard
# OpenAI: platform.openai.com/usage
# Anthropic: console.anthropic.com/settings/usage

# Implement exponential backoff
# Add to backend/app/chains/generator.py
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10)
)
async def generate_cv_with_retry(...):
    # CV generation logic
    pass
```

**API key issues**:
```bash
# Verify API key format
echo $OPENAI_API_KEY | wc -c  # Should be ~50+ characters

# Test API key manually
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

#### 6. Disk Space Issues

**Symptoms**:
- "No space left on device" errors
- CV generation fails
- Service crashes

**Diagnosis**:
```bash
# Check disk usage
df -h
du -sh /opt/cv_builder/*
du -sh /opt/cv_builder/output/cvs/*

# Find large files
find /opt/cv_builder -type f -size +100M
```

**Solutions**:
```bash
# Clean old CV archives (keep last 90 days)
find /opt/cv_builder/output/cvs -name "*.tex" -mtime +90 -delete

# Clean logs
sudo journalctl --vacuum-time=30d

# Compress old CVs
cd /opt/cv_builder/output/cvs
tar -czf archive_2023.tar.gz *.tex
# Move to backup storage
```

#### 7. SSL Certificate Issues

**Symptoms**:
- "Certificate expired" errors
- Browser security warnings
- HTTPS not working

**Solutions**:
```bash
# Check certificate expiration
sudo certbot certificates

# Renew certificate
sudo certbot renew

# Test renewal
sudo certbot renew --dry-run

# Force renewal (if needed)
sudo certbot renew --force-renewal
```


### Performance Optimization

#### 1. Backend Optimization

**Increase workers** (for multi-core servers):
```ini
# /etc/systemd/system/cv-builder.service
ExecStart=/opt/cv_builder/backend/venv/bin/uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4  # Number of CPU cores
```

**Enable caching** (for repeated requests):
```python
# backend/app/main.py
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend

@app.on_event("startup")
async def startup():
    FastAPICache.init(InMemoryBackend())
```

#### 2. Frontend Optimization

**Build optimization**:
```bash
# Production build with optimizations
cd frontend
npm run build

# Verify build size
du -sh dist/
```

**Nginx caching**:
```nginx
location / {
    root /opt/cv_builder/frontend/dist;
    
    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

#### 3. Database Optimization (if added)

**If you add PostgreSQL for multi-user support**:
```bash
# Connection pooling
# Use pgbouncer or SQLAlchemy pool settings

# Indexing
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_cvs_created_at ON cvs(created_at);
```

---

## Deployment Checklist

### Pre-Deployment

- [ ] Code reviewed and tested
- [ ] Dependencies updated and audited
- [ ] Environment variables configured
- [ ] SSL certificate obtained
- [ ] Backup strategy implemented
- [ ] Monitoring configured
- [ ] Documentation updated

### Deployment

- [ ] Server provisioned and secured
- [ ] Application deployed
- [ ] Systemd service configured
- [ ] Nginx reverse proxy configured
- [ ] Firewall rules configured
- [ ] Health checks passing
- [ ] Logs accessible

### Post-Deployment

- [ ] End-to-end testing completed
- [ ] Performance benchmarks met
- [ ] Monitoring alerts configured
- [ ] Backup verified
- [ ] Documentation updated
- [ ] Team notified


---

## Quick Reference

### Essential Commands

```bash
# Service management
sudo systemctl start cv-builder
sudo systemctl stop cv-builder
sudo systemctl restart cv-builder
sudo systemctl status cv-builder

# View logs
sudo journalctl -u cv-builder -f
tail -f /var/log/cv_builder/app.log

# Backup
/opt/cv_builder/backup.sh

# Health check
curl http://localhost:8000/health

# Nginx
sudo systemctl restart nginx
sudo nginx -t

# SSL renewal
sudo certbot renew
```

### Important Paths

```
/opt/cv_builder/                    # Application root
/opt/cv_builder/.env                # Configuration
/opt/cv_builder/runtime/            # Active session
/opt/cv_builder/output/cvs/         # CV archives
/var/log/cv_builder/                # Application logs
/etc/systemd/system/cv-builder.service  # Service config
/etc/nginx/sites-available/cv-builder   # Nginx config
```

### Support Resources

- **Documentation**: [README.md](README.md)
- **GitHub Issues**: [github.com/user/cv_builder/issues](https://github.com/user/cv_builder/issues)
- **LangChain Docs**: [python.langchain.com](https://python.langchain.com)
- **FastAPI Docs**: [fastapi.tiangolo.com](https://fastapi.tiangolo.com)
- **LangSmith**: [smith.langchain.com](https://smith.langchain.com)

---

## Conclusion

This deployment guide covers production deployment considerations for the AI CV Builder. The application is designed primarily for local/personal use, but can be deployed to production environments with proper configuration.

**Key Takeaways**:
- Use HTTPS in production
- Secure API keys and tokens
- Implement regular backups
- Monitor application health
- Keep dependencies updated
- Follow security best practices

For questions or issues, refer to the [README.md](README.md) troubleshooting section or open a GitHub issue.

---

**Document Version**: 1.1  
**Last Updated**: 2025-01-15  
**Validates Requirements**: 11.1 (Persistent Credentials and Configuration), 11.7 (Security Notes)  
**Related Documentation**: [README.md](README.md), [.env.example](.env.example), [SETUP.md](SETUP.md), [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
