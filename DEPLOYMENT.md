# Deployment Guide

This document provides comprehensive instructions for deploying the FastAPI LangGraph Agent application.

## Quick Start (Development)

### Prerequisites

- Python 3.11+
- pip or poetry package manager
- PostgreSQL 14+ (optional for development, required for production)
- OpenAI API key

### Local Development Setup

1. **Clone and navigate to the project**

   ```bash
   cd fastapi-langgraph-agent
   ```

2. **Create virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**

   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

5. **Start development server**

   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

6. **Access application**
   - API Documentation: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc
   - Health Check: http://127.0.0.1:8000/health

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Build and start services**

   ```bash
   docker-compose up -d
   ```

2. **Verify services are running**

   ```bash
   docker-compose ps
   ```

3. **Check application logs**

   ```bash
   docker-compose logs -f app
   ```

4. **Access application**
   - API: http://localhost:8000
   - Swagger UI: http://localhost:8000/docs
   - PostgreSQL: localhost:5432

### Individual Docker Build

1. **Build image**

   ```bash
   docker build -t fastapi-langgraph-agent:latest .
   ```

2. **Run container**
   ```bash
   docker run -p 8000:8000 \
     -e OPENAI_API_KEY=your_key_here \
     -e POSTGRES_HOST=db \
     -e POSTGRES_USER=postgres \
     -e POSTGRES_PASSWORD=postgres \
     fastapi-langgraph-agent:latest
   ```

## Production Deployment

### Prerequisites

- Docker & Docker Compose
- PostgreSQL 14+ database
- OpenAI API key
- Langfuse account (optional, for tracing)
- Prometheus + Grafana (optional, for monitoring)

### Environment Configuration

Create `.env.production`:

```bash
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your_secure_random_key_here

# Database
POSTGRES_HOST=your_postgres_host
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=secure_password
POSTGRES_DB=langgraph_agent

# OpenAI
OPENAI_API_KEY=sk-...

# Langfuse (optional)
LANGFUSE_PUBLIC_KEY=your_public_key
LANGFUSE_SECRET_KEY=your_secret_key
LANGFUSE_HOST=https://cloud.langfuse.com

# Application
DEFAULT_LLM_MODEL=gpt-4o-mini
LOG_LEVEL=INFO
RATE_LIMIT_ENDPOINTS_CHAT=100/1minute
```

### Deploy Steps

1. **Prepare server**
   - Install Docker & Docker Compose
   - Configure firewall to allow port 8000
   - Set up SSL certificates (nginx/reverse proxy recommended)

2. **Clone repository**

   ```bash
   git clone <repository_url>
   cd fastapi-langgraph-agent
   ```

3. **Create production docker-compose.yml**

   ```bash
   cp docker-compose.yml docker-compose.prod.yml
   # Edit for production settings (environment, resources, etc.)
   ```

4. **Deploy**

   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

5. **Verify deployment**
   ```bash
   curl http://localhost:8000/health
   ```

### Health Checks

The application provides health check endpoints:

```bash
# Basic health check
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "production",
  "components": {
    "api": "healthy",
    "database": "healthy"
  },
  "timestamp": "2026-01-28T05:30:00.000000"
}
```

## Database Management

### Initialize Database

The application automatically creates tables on first run. If you need manual initialization:

```bash
docker-compose exec app python -c "
from app.services.database import DatabaseService
db = DatabaseService()
db.init_db()
"
```

### Database Backup

```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U postgres langgraph_agent > backup.sql

# Restore from backup
docker-compose exec -T postgres psql -U postgres langgraph_agent < backup.sql
```

## Monitoring & Observability

### Prometheus Metrics

Metrics are exposed at `/metrics` endpoint:

```bash
curl http://localhost:8000/metrics
```

### Grafana Dashboard

Access Grafana at http://localhost:3000 with default credentials:

- Username: admin
- Password: admin

### Langfuse Tracing

LLM operations are automatically traced to Langfuse. View traces at:

```
https://cloud.langfuse.com/dashboard
```

## Troubleshooting

### Application won't start

1. Check database connection: `docker-compose ps`
2. Verify environment variables: `cat .env`
3. Check logs: `docker-compose logs app`
4. Ensure port 8000 is available: `netstat -an | grep 8000`

### Database connection errors

1. Verify PostgreSQL is running: `docker-compose ps postgres`
2. Check credentials in `.env`
3. Test connection: `psql -h localhost -U postgres -d langgraph_agent`

### LLM API errors

1. Verify OpenAI API key is set
2. Check API rate limits
3. Verify model name is correct in `.env`

### Performance issues

1. Check database indexes: `docker-compose exec postgres psql -c "\\d langgraph_agent.*"`
2. Monitor resource usage: `docker stats`
3. Scale horizontally with multiple app instances

## Scaling

### Horizontal Scaling with Docker Compose

```yaml
services:
  app:
    deploy:
      replicas: 3
  app-nginx:
    image: nginx:latest
    ports:
      - "8000:80"
    depends_on:
      - app
```

### Load Balancing

Use Nginx as reverse proxy:

```nginx
upstream app {
    server app:8000;
    server app:8001;
    server app:8002;
}

server {
    listen 80;
    location / {
        proxy_pass http://app;
    }
}
```

## Security Considerations

1. **Environment Variables**: Never commit `.env` files
2. **API Keys**: Use secrets management (AWS Secrets Manager, HashiCorp Vault)
3. **Database**: Use strong passwords, enable SSL
4. **Rate Limiting**: Configured per endpoint, adjust as needed
5. **CORS**: Configure allowed origins in settings
6. **JWT Tokens**: Set secure SECRET_KEY in production

## Maintenance

### Regular Tasks

- Monitor application logs
- Check database disk usage
- Update dependencies: `pip install --upgrade -r requirements.txt`
- Backup database regularly
- Monitor Prometheus metrics

### Logs Location

- Docker: `docker-compose logs app`
- Files: `logs/` directory (if configured)
- Structured logging with context binding

## Rollback Procedure

```bash
# Stop current deployment
docker-compose down

# Switch to previous version
git checkout previous_version

# Rebuild and restart
docker-compose up -d
```

## Support

For issues and questions:

1. Check application logs: `docker-compose logs app`
2. Review AGENTS.md for development guidelines
3. Check health endpoint: `/health`
4. Monitor Grafana dashboard for metrics

## Version Information

- **Application Version**: 1.0.0
- **Python**: 3.11+
- **FastAPI**: 0.121.0+
- **LangGraph**: 1.0.2+
- **PostgreSQL**: 14+
