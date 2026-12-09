
#!/bin/bash

URL="$1"

if [ -z "$URL" ]; then
    echo "Please provide application URL"
    exit 1
fi

echo "Checking application health..."

for i in {1..5}
do
    if curl -fsS "$URL/health"; then
        echo ""
        echo "Application is healthy!"
        exit 0
    fi

    echo "Health check attempt $i failed"
    sleep 3
done

echo "Application health check failed!"
exit 1
