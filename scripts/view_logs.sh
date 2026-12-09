
#!/bin/bash

echo "========== NGINX LOGS =========="
docker logs --tail 20 greenops-nginx

echo ""
echo "========== BLUE APPLICATION LOGS =========="
docker logs --tail 20 greenops-blue

echo ""
echo "========== GREEN APPLICATION LOGS =========="
docker logs --tail 20 greenops-green
