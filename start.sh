#!/bin/bash

# Vehicle Marketplace - Quick Start Script

echo "🚗 Vehicle Marketplace API - Quick Start"
echo "========================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✅ .env file created"
    elif [ -f .env.development ]; then
        cp .env.development .env
        echo "✅ .env file created from .env.development"
    else
        echo "❌ Error: No environment file template found"
        exit 1
    fi
    echo ""
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "🐳 Starting services with Docker Compose..."
echo ""

# Start services
docker-compose up -d

# Wait for services to be healthy
echo ""
echo "⏳ Waiting for services to be ready..."
sleep 5

# Check service status
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "✅ Services started successfully!"
echo ""
echo "🌐 Access Points:"
echo "   - API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/api/v1/docs"
echo "   - Health Check: http://localhost:8000/health"
echo ""
echo "📖 Quick Test:"
echo "   curl http://localhost:8000/health"
echo ""
echo "📚 Documentation:"
echo "   - README.md - Full documentation"
echo "   - SETUP_GUIDE.md - Setup instructions"
echo "   - API_EXAMPLES.md - API usage examples"
echo ""
echo "🔧 Useful Commands:"
echo "   - View logs: docker-compose logs -f api"
echo "   - Stop services: docker-compose down"
echo "   - Restart API: docker-compose restart api"
echo ""
echo "Happy coding! 🚀"

