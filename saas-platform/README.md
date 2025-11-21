# AI Agents SaaS Platform

A production-ready SaaS platform for managing and executing AI agents on demand. Built with FastAPI, React, PostgreSQL, Redis, and Celery.

## Features

- **Multi-Framework Support**: Execute agents built with CrewAI, AutoGen, Agno, LangGraph, or custom implementations
- **Async Execution**: Background job processing with Celery and Redis
- **RESTful API**: Complete API for agent management and execution
- **Web Dashboard**: React-based UI for managing agents and viewing executions
- **Authentication**: JWT-based authentication and authorization
- **Production-Ready**: Docker containerization, logging, error handling, and monitoring
- **8+ Pre-built Agents**: Sample agents across healthcare, finance, e-commerce, HR, cybersecurity, and more

## Architecture

```
saas-platform/
├── backend/               # FastAPI backend application
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── agents/       # Agent executors
│   │   ├── core/         # Configuration, security, logging
│   │   ├── db/           # Database session and seed data
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   └── tasks/        # Celery tasks
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/             # React frontend application
│   ├── src/
│   │   ├── components/  # React components
│   │   └── context/     # Auth context
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yml   # Multi-container orchestration
```

## Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: SQL toolkit and ORM
- **PostgreSQL**: Production-grade database
- **Celery**: Distributed task queue
- **Redis**: Message broker and result backend
- **JWT**: Token-based authentication

### Frontend
- **React**: UI library
- **React Router**: Client-side routing
- **Axios**: HTTP client

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/500-AI-Agents-Projects.git
cd 500-AI-Agents-Projects/saas-platform
```

2. Create environment file:
```bash
cp backend/.env.example backend/.env
```

3. Update the `SECRET_KEY` in `backend/.env`:
```env
SECRET_KEY=your-super-secret-key-here-at-least-32-characters-long
```

4. Start the platform:
```bash
docker-compose up -d
```

5. Wait for services to be ready (about 30 seconds), then seed the database:
```bash
docker-compose exec backend python -m app.db.seed_data
```

6. Access the platform:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs

### Default Credentials

```
Email: demo@example.com
Password: demo123456
```

## Usage

### 1. Login

Navigate to http://localhost:3000 and login with the demo credentials.

### 2. Browse Agents

Click on "Agents" to see all available AI agents. The platform includes 8 pre-built agents:

- Medical Diagnosis Assistant (Healthcare)
- Financial Advisor Bot (Finance)
- Customer Support Agent (Customer Service)
- E-commerce Product Recommender (E-commerce)
- Content Generator (Media)
- Code Review Assistant (Development)
- HR Recruitment Screener (HR)
- Cybersecurity Threat Analyzer (Cybersecurity)

### 3. Execute an Agent

1. Click "Execute Agent" on any agent card
2. Enter input data in JSON format
3. Click "Start Execution"
4. View execution status in "Executions" page

### 4. Monitor Executions

The "Executions" page shows:
- Execution status (pending, running, completed, failed)
- Input/output data
- Execution duration
- Error messages (if any)

## API Documentation

### Authentication

#### Register
```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe"
}
```

#### Login
```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

### Agents

#### List Agents
```bash
GET /api/v1/agents
Authorization: Bearer <token>
```

#### Get Agent Details
```bash
GET /api/v1/agents/{agent_id}
Authorization: Bearer <token>
```

#### Create Agent
```bash
POST /api/v1/agents
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "My Agent",
  "description": "Agent description",
  "framework": "custom",
  "category": "general",
  "config": {},
  "input_schema": {}
}
```

### Executions

#### Execute Agent
```bash
POST /api/v1/executions
Authorization: Bearer <token>
Content-Type: application/json

{
  "agent_id": "<uuid>",
  "input_data": {
    "key": "value"
  }
}
```

#### List Executions
```bash
GET /api/v1/executions
Authorization: Bearer <token>
```

#### Get Execution Details
```bash
GET /api/v1/executions/{execution_id}
Authorization: Bearer <token>
```

## Development

### Running Locally (without Docker)

#### Backend

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/agents_saas"
export REDIS_URL="redis://localhost:6379/0"
export CELERY_BROKER_URL="redis://localhost:6379/1"
export SECRET_KEY="your-secret-key"
```

3. Run migrations and seed data:
```bash
python -m app.db.seed_data
```

4. Start the API server:
```bash
uvicorn app.main:app --reload
```

5. Start Celery worker (in another terminal):
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

#### Frontend

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm start
```

## Adding Custom Agents

### 1. Create Agent Executor

Create a new file in `backend/app/agents/your_agent.py`:

```python
def execute_your_agent(agent, input_data):
    # Your agent logic here
    return {
        "status": "success",
        "output": {
            "result": "Your result here"
        }
    }
```

### 2. Register in Registry

Update `backend/app/agents/registry.py` to include your agent framework.

### 3. Create Agent via API

Use the API or database to create an agent entry with your custom framework.

## Production Deployment

### Environment Variables

Set these environment variables in production:

```env
# Security
SECRET_KEY=<strong-random-secret-key>
DEBUG=false

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db

# Redis
REDIS_URL=redis://redis-host:6379/0
CELERY_BROKER_URL=redis://redis-host:6379/1
CELERY_RESULT_BACKEND=redis://redis-host:6379/2

# CORS (adjust for your domain)
CORS_ORIGINS=["https://yourdomain.com"]

# API Keys (if using external AI services)
OPENAI_API_KEY=your-openai-key
```

### Deployment Checklist

- [ ] Generate strong `SECRET_KEY`
- [ ] Set `DEBUG=false`
- [ ] Configure production database
- [ ] Set up Redis instance
- [ ] Configure CORS for your domain
- [ ] Set up HTTPS/SSL certificates
- [ ] Configure reverse proxy (nginx)
- [ ] Set up monitoring and logging
- [ ] Configure backups
- [ ] Set up CI/CD pipeline

## Troubleshooting

### Database Connection Issues

If you see database connection errors:

```bash
# Check if database is running
docker-compose ps

# View database logs
docker-compose logs db

# Restart services
docker-compose restart
```

### Celery Worker Not Processing Tasks

```bash
# Check Celery worker logs
docker-compose logs celery_worker

# Restart Celery worker
docker-compose restart celery_worker
```

### Frontend Can't Connect to Backend

1. Check CORS settings in `backend/app/core/config.py`
2. Ensure backend is running: http://localhost:8000/health
3. Check browser console for errors

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE) file for details.

## Support

For issues, questions, or suggestions:

- Open an issue on GitHub
- Check the API documentation at http://localhost:8000/api/docs

## Roadmap

- [ ] Add more agent frameworks (LangChain, Haystack)
- [ ] Implement agent versioning
- [ ] Add agent marketplace
- [ ] Implement webhook notifications
- [ ] Add usage analytics and metrics
- [ ] Implement rate limiting
- [ ] Add agent testing framework
- [ ] Support for agent chaining/workflows
- [ ] Multi-tenancy support
- [ ] GraphQL API

## Acknowledgments

Built as part of the 500-AI-Agents-Projects initiative to demonstrate production-ready AI agent implementations.
