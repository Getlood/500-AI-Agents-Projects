.PHONY: help build up down restart logs seed clean test

help:
	@echo "AI Agents SaaS Platform - Makefile Commands"
	@echo ""
	@echo "  make build      - Build Docker containers"
	@echo "  make up         - Start all services"
	@echo "  make down       - Stop all services"
	@echo "  make restart    - Restart all services"
	@echo "  make logs       - View logs (all services)"
	@echo "  make seed       - Seed database with sample data"
	@echo "  make clean      - Remove containers and volumes"
	@echo "  make test       - Run tests"
	@echo ""

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services starting..."
	@echo "Frontend: http://localhost:3000"
	@echo "Backend:  http://localhost:8000"
	@echo "API Docs: http://localhost:8000/api/docs"
	@echo ""
	@echo "Run 'make seed' to populate database with sample agents"

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-celery:
	docker-compose logs -f celery_worker

logs-frontend:
	docker-compose logs -f frontend

seed:
	docker-compose exec backend python -m app.db.seed_data
	@echo "Database seeded successfully!"
	@echo "Demo credentials: demo@example.com / demo123456"

clean:
	docker-compose down -v
	@echo "Containers and volumes removed"

test:
	docker-compose exec backend pytest
	@echo "Tests completed"

shell-backend:
	docker-compose exec backend /bin/bash

shell-db:
	docker-compose exec db psql -U postgres agents_saas

status:
	docker-compose ps
