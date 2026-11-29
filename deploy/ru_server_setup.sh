#!/usr/bin/env bash
# Установка российской половины Quran Nur. Безопасна на занятой машине:
# ничего существующего не выключает, не удаляет и не трогает фаервол.
#
# Запуск на сервере от root:
#   git clone --depth 1 https://github.com/swift325-prog/qurannur /opt/qurannur-src
#   printf 'dns_gcore_apitoken = ТОКЕН\n' > /root/gcore.ini
#   bash /opt/qurannur-src/deploy/ru_server_setup.sh /root/gcore.ini
#
# Домен один — qurannur.com. Сертификат выпускается подтверждением через
# DNS-запись (DNS-01), а не обращением к сайту: при геобалансировке проверяющий
# сервер Let's Encrypt находится не в России и обратился бы не к нам.
set -euo pipefail

DOMAIN=qurannur.com
# Свои папки для сертификата: на машине может уже работать системный certbot
# с сертификатами других сайтов. Общая /etc/letsencrypt привела бы к тому, что
# при продлении каждый certbot трогал бы чужие сертификаты — без нужных плагинов.
CD=/etc/letsencrypt-gcore
WD=/var/lib/letsencrypt-gcore
LD=/var/log/letsencrypt-gcore
GCORE_INI="${1:?укажи путь к gcore.ini}"
[ -f "$GCORE_INI" ] || { echo "нет файла $GCORE_INI"; exit 1; }
[ "$(id -u)" = 0 ] || { echo "нужен root"; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "== проверки перед установкой =="
if command -v apache2 >/dev/null && systemctl is-active --quiet apache2; then
  echo "на машине работает apache2 и занимает порты. Останови его или скажи мне —"
  echo "сделаю конфиг под apache. Ничего не меняю, выхожу."; exit 1
fi
if [ -e /etc/nginx/sites-enabled/"$DOMAIN" ]; then
  echo "сайт уже настроен, просто обновляю файлы"; SKIP_SETUP=1
else SKIP_SETUP=0; fi

echo "== пакеты (ставим только то, чего нет) =="
export DEBIAN_FRONTEND=noninteractive
need=""
for p in nginx git rsync python3-venv; do dpkg -s "$p" >/dev/null 2>&1 || need="$need $p"; done
if [ -n "$need" ]; then apt-get update -qq; apt-get install -y -qq $need; else echo "всё уже стоит"; fi

echo "== certbot с плагином Gcore в отдельном окружении =="
# в своё окружение, чтобы не тронуть тот certbot, которым выпущены сертификаты других сайтов
if [ ! -x /opt/certbot-gcore/bin/certbot ]; then
  python3 -m venv /opt/certbot-gcore
  /opt/certbot-gcore/bin/pip install -q --upgrade pip
fi
/opt/certbot-gcore/bin/pip install -q certbot certbot-dns-gcore
install -d -m 700 "$CD" "$WD" "$LD"
install -m 600 "$GCORE_INI" "$CD"/gcore.ini

echo "== файлы сайта =="
install -d -o www-data -g www-data /var/www/qurannur
install -m 755 "$HERE/mirror_deploy.sh" /usr/local/bin/qurannur-update
/usr/local/bin/qurannur-update

if [ "$SKIP_SETUP" = 0 ]; then
  echo "== сертификат (DNS-01, без обращения к сайту) =="
  /opt/certbot-gcore/bin/certbot certonly --non-interactive --agree-tos \
    --register-unsafely-without-email \
    --config-dir "$CD" --work-dir "$WD" --logs-dir "$LD" \
    --authenticator dns-gcore \
    --dns-gcore-credentials "$CD"/gcore.ini \
    --dns-gcore-propagation-seconds 120 \
    -d "$DOMAIN" -d "www.$DOMAIN"

  echo "== наш сайт добавляется рядом с существующими =="
  cp -f "$HERE/nginx-qurannur.conf" /etc/nginx/sites-available/"$DOMAIN"
  sed -i "s|# ssl_certificate |ssl_certificate |; s|# ssl_certificate_key |ssl_certificate_key |; \
          s|/etc/letsencrypt/live/|$CD/live/|" /etc/nginx/sites-available/"$DOMAIN"
  ln -sf /etc/nginx/sites-available/"$DOMAIN" /etc/nginx/sites-enabled/"$DOMAIN"
  # ВАЖНО: sites-enabled/default не удаляем — там может жить другой сайт
  nginx -t && systemctl reload nginx

  echo "== обновление сайта раз в 15 минут и продление сертификата =="
  printf '*/15 * * * * root /usr/local/bin/qurannur-update >/var/log/qurannur-update.log 2>&1\n' \
    > /etc/cron.d/qurannur
  printf '17 3 * * * root /opt/certbot-gcore/bin/certbot renew --quiet --cert-name %s --config-dir %s --work-dir %s --logs-dir %s --deploy-hook "systemctl reload nginx"\n' \
    "$DOMAIN" "$CD" "$WD" "$LD" > /etc/cron.d/qurannur-cert
else
  nginx -t && systemctl reload nginx
fi

echo
echo "Фаервол и системный certbot не тронуты намеренно: на машине работают"
echo "другие сайты. Наш сертификат живёт отдельно, в $CD."
echo
echo "Проверка самой машины, не затрагивая DNS:"
echo "  IP=\$(hostname -I | awk '{print \$1}')"
echo "  curl -ks --resolve $DOMAIN:443:\$IP https://$DOMAIN/ | head -c 200; echo"
