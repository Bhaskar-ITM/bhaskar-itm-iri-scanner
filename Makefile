.PHONY: help install dev build start stop restart logs clean deploy init-db backup

help:
	@echo "IRI Scanner - Available Commands"
	@echo "================================="
	@echo "  make install    - Install dependencies"
	@echo "  make dev        - Start development environment"
	@echo "  make build      - Build Docker containers"
	@echo "  make start      - Start all services"
	@echo "  make stop       - Stop all services"
	@echo "  make restart    - Restart all services"
	@echo "  make logs       - View logs"
	@echo "  make init-db    - Initialize database"
	@echo "  make backup     - Backup database"
	@echo "  make clean      - Clean up containers and volumes"
	@echo "  make deploy     - Full deployment"

install:
	@echo "📦 Installing dependencies..."
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

dev:
	@echo "🚀 Starting development environment..."
	docker-compose up

build:
	@echo "🔨 Building Docker containers..."
	docker-compose build

start:
	@echo "▶️  Starting services..."
	docker-compose up -d
	@echo "✅ Services started!"
	@echo "Frontend: http://localhost:5173"
	@echo "Backend: http://localhost:8001"

stop:
	@echo "⏹️  Stopping services..."
	docker-compose down

restart:
	@echo "🔄 Restarting services..."
	docker-compose restart

logs:
	@echo "📋 Viewing logs..."
	docker-compose logs -f

init-db:
	@echo "📊 Initializing database..."
	docker-compose exec backend python init_db.py

backup:
	@echo "💾 Backing up database..."
	docker-compose exec postgres pg_dump -U postgres iri_scanner > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Backup created!"

clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	@echo "✅ Cleanup complete!"

deploy:
	@echo "🚀 Deploying application..."
	./deploy.sh
