#!/usr/bin/env bash
# Разовая настройка российской машины для Quran Nur.
# Запускать на свежей Ubuntu 24.04 от root:
#   bash ru_server_setup.sh /путь/к/gcore.ini
# В gcore.ini одна строка: dns_gcore_apitoken = <токен из панели Gcore>
#
# Домен один — qurannur.com. Сертификат выпускается подтверждением через
# DNS-запись (DNS-01), а не обращением к сайту: при геобалансировке проверяющий
# сервер Let's Encrypt находится не в России и обратился бы не к нам.
set -euo pipefail

DOMAIN=qurannur.com
GCORE_INI="${1:?укажи путь к gcore.ini}"
[ -f "$GCORE_INI" ] || { echo "нет файла $GCORE_INI"; exit 1; }

echo "== пакеты =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq nginx git rsync python3-venv python3-pip ufw

echo "== certbot и плагин Gcore в отдельном окружении =="
python3 -m venv /opt/certbot
/opt/certbot/bin/pip install -q --upgrade pip
/opt/certbot/bin/pip install -q certbot certbot-dns-gcore
ln -sf /opt/certbot/bin/certbot /usr/local/bin/certbot

install -d -m 700 /etc/letsencrypt
install -m 600 "$GCORE_INI" /etc/letsencrypt/gcore.ini

echo "== сайт =="
install -d -o www-data -g www-data /var/www/qurannur
cp -f "$(dirname "$0")/mirror_deploy.sh" /usr/local/bin/qurannur-update
chmod +x /usr/local/bin/qurannur-update
/usr/local/bin/qurannur-update

echo "== сертификат (DNS-01, без обращения к сайту) =="
certbot certonly --non-interactive --agree-tos --register-unsafely-without-email \
  --authenticator dns-gcore \
  --dns-gcore-credentials /etc/letsencrypt/gcore.ini \
  --dns-gcore-propagation-seconds 120 \
  -d "$DOMAIN" -d "www.$DOMAIN"

echo "== nginx =="
cp -f "$(dirname "$0")/nginx-qurannur.conf" /etc/nginx/sites-available/"$DOMAIN"
sed -i "s|# ssl_certificate |ssl_certificate |; s|# ssl_certificate_key |ssl_certificate_key |" \
  /etc/nginx/sites-available/"$DOMAIN"
ln -sf /etc/nginx/sites-available/"$DOMAIN" /etc/nginx/sites-enabled/"$DOMAIN"
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

echo "== обновление сайта раз в 15 минут и продление сертификата =="
cat > /etc/cron.d/qurannur <<'CRON'
*/15 * * * * root /usr/local/bin/qurannur-update >/var/log/qurannur-update.log 2>&1
CRON
systemctl enable --now certbot.timer 2>/dev/null || \
  printf '17 3 * * * root certbot renew --quiet\n' > /etc/cron.d/qurannur-cert

echo "== простая защита =="
ufw allow OpenSSH >/dev/null
ufw allow 80,443/tcp >/dev/null
ufw --force enable >/dev/null

echo
echo "готово. Проверь машину по её адресу, не трогая DNS:"
echo "  curl -ki --resolve $DOMAIN:443:\$(curl -s ifconfig.me) https://$DOMAIN/ | head -1"
echo "После этого в Gcore ставь геобалансировку: Россия — на этот адрес,"
echo "всё остальное — на адреса GitHub Pages."
