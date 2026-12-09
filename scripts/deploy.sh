
#!/bin/bash

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

rollback() {
    echo "Rolling back to Blue..."

    cp nginx/blue.conf nginx/nginx.conf

    if docker exec greenops-nginx nginx -t &&
       docker exec greenops-nginx nginx -s reload; then
        echo "Rollback successful! Blue is active."
    else
        echo "ERROR: Automatic rollback failed. Check Nginx."
        exit 2
    fi
}

echo "Starting Blue-Green deployment..."

echo "Preparing Green configuration..."
cp nginx/green.conf nginx/nginx.conf

if ! docker exec greenops-nginx nginx -t; then
    echo "Green configuration or upstream check failed!"
    rollback
    exit 1
fi

if ! docker exec greenops-nginx nginx -s reload; then
    echo "Nginx reload failed!"
    rollback
    exit 1
fi

echo "Checking Green application health..."

if ./scripts/health_check.sh http://localhost:8080; then
    echo "Green deployment successful!"
    exit 0
else
    echo "Green health check failed!"
    rollback
    exit 1
fi
