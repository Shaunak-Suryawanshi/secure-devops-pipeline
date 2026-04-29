#!/bin/bash

# Wait for Redis to be ready
echo "Waiting for Redis to be ready..."
while ! python -c "import redis; r = redis.Redis(host='$REDIS_HOST', port=$REDIS_PORT); r.ping()" 2>/dev/null; do
    echo "Redis is unavailable - sleeping"
    sleep 2
done
echo "Redis is up!"

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Collect static files (optional, for production)
# python manage.py collectstatic --noinput

# Start the application
echo "Starting Django application..."
exec "$@"
