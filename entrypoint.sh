#!/bin/bash
set -e

mkdir -p /var/log
touch /var/log/cron.log

# Конвертируем CRLF -> LF и выкладываем в cron.d
awk '{ sub(/\r$/, ""); print }' /app/crontab.txt > /etc/cron.d/rss-cron
chmod 0644 /etc/cron.d/rss-cron
echo "=== /etc/cron.d/rss-cron ==="
cat -n /etc/cron.d/rss-cron

# Первый запуск сразу
echo "▶ Первый запуск generate_rss.py"
 /usr/bin/xvfb-run -a /usr/local/bin/python /app/generate_rss.py >> /var/log/cron.log 2>&1 || true

# Старт cron (в фоне) и «хвост» логов
cron
echo "=== Tailing /var/log/cron.log ==="
tail -F /var/log/cron.log
