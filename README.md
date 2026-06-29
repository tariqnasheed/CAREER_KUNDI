"""# CareerKundi

**Next-generation agentic AI career platform.**

## Architecture

- **Frontend**: Next.js 14 + TypeScript + Tailwind CSS + shadcn/ui
- **Backend**: FastAPI + SQLAlchemy Async + Celery + Redis
- **AI**: LangGraph multi-agent system + Google Gemini API
- **Vector DB**: ChromaDB for RAG
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Containerization**: Docker + Docker Compose
- **Package Management**: `uv` (with `requirements.txt` fallback)

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Git

### Local Development

1. Clone and navigate:
```bash
cd careerkundi
```

2. Copy environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. Start all services:
```bash
docker-compose up -d
```

4. Initialize database:
```bash
docker-compose exec app python scripts/init_db.py
```

5. Seed job roles:
```bash
docker-compose exec app python scripts/seed_job_roles.py
```

6. Access:
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/api/v1/docs
- MCP Server: http://localhost:3001

### Database Schema

See `backend/app/models/` for complete SQLAlchemy models.

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `GEMINI_API_KEY` | Google Gemini API key | Yes |
| `SECRET_KEY` | JWT signing secret | Yes |
| `ENCRYPTION_KEY` | AES-256 key for API key storage | Yes |
| `SERP_API_KEY` | SerpAPI for web search | No |
| `BRAVE_API_KEY` | Brave Search API | No |

## Production Deployment

1. Update `.env` with production values
2. Run `docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d`
3. Configure reverse proxy (nginx/traefik) with SSL
4. Run database migrations: `alembic upgrade head`

## Security

- JWT authentication with refresh tokens
- AES-256 encryption for sensitive data
- Rate limiting per user and IP
- Input sanitization and SQL injection prevention
- CORS strict origin policy
- Security headers (HSTS, CSP, X-Frame-Options)

## License

Proprietary - CareerKundi
"""
