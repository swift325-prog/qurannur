#!/usr/bin/env bash
# Осмотр машины перед установкой. Только читает, ничего не меняет.
# Запуск: bash <(curl -fsSL https://raw.githubusercontent.com/swift325-prog/qurannur/main/deploy/probe_ru_server.sh)
echo "=== система ==="; . /etc/os-release 2>/dev/null; echo "${PRETTY_NAME:-неизвестно}"; uname -m
echo; echo "=== кто слушает 80 и 443 ==="
(ss -ltnp 2>/dev/null || netstat -ltnp 2>/dev/null) | grep -E ':(80|443)\b' || echo "никто"
echo; echo "=== nginx ==="
if command -v nginx >/dev/null; then nginx -v 2>&1; echo "включённые сайты:"; ls -1 /etc/nginx/sites-enabled/ 2>/dev/null || echo "каталога sites-enabled нет"
else echo "nginx не установлен"; fi
echo; echo "=== apache (если есть, порты заняты им) ==="
command -v apache2 >/dev/null && apache2 -v 2>&1 | head -1 || echo "нет"
echo; echo "=== docker ==="
command -v docker >/dev/null && docker ps --format '{{.Names}} {{.Ports}}' 2>/dev/null || echo "нет"
echo; echo "=== сертификаты ==="
ls -1 /etc/letsencrypt/live/ 2>/dev/null || echo "нет"
command -v certbot >/dev/null && certbot --version 2>&1 || echo "certbot не установлен"
echo; echo "=== фаервол ==="
command -v ufw >/dev/null && ufw status 2>/dev/null | head -5 || echo "ufw нет"
echo "порт SSH:"; grep -E '^\s*Port\s' /etc/ssh/sshd_config 2>/dev/null || echo "22 (по умолчанию)"
echo; echo "=== место и память ==="
df -h / | tail -1; free -m | awk '/Mem:/{print "память: "$2" МБ, свободно "$7" МБ"}'
echo; echo "=== занято ли имя qurannur ==="
grep -rl qurannur /etc/nginx/ 2>/dev/null || echo "нет, чисто"
