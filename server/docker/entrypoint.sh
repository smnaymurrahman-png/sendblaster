#!/bin/sh
# Prepare the Laravel app, wait for the database, migrate, then start PHP-FPM.
set -e
cd /var/www/html

echo "Installing PHP dependencies…"
composer install --no-dev --optimize-autoloader --no-interaction

# Generate an app key on first run if one isn't set.
if ! grep -q "^APP_KEY=base64" .env 2>/dev/null; then
    php artisan key:generate --force || true
fi

echo "Waiting for the database and running migrations…"
for i in $(seq 1 30); do
    if php artisan migrate --force; then
        break
    fi
    echo "  database not ready yet, retrying ($i)…"
    sleep 2
done

php artisan config:cache
php artisan route:cache
chown -R www-data:www-data storage bootstrap/cache

echo "SendBlaster server ready."
exec "$@"
