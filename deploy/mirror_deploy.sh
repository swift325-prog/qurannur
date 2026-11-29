#!/usr/bin/env bash
# Обновление зеркала Quran Nur на российской машине.
# Запускать на VPS: bash mirror_deploy.sh
# Берёт свежую сборку из GitHub и раскладывает в /var/www/qurannur.
set -euo pipefail

REPO=https://github.com/swift325-prog/qurannur.git
WORK=/opt/qurannur-src
TARGET=/var/www/qurannur

if [ ! -d "$WORK/.git" ]; then
  git clone --depth 1 "$REPO" "$WORK"
else
  git -C "$WORK" fetch --depth 1 origin main
  git -C "$WORK" reset --hard origin/main
fi

mkdir -p "$TARGET"
rsync -a --delete "$WORK/site/" "$TARGET/"
chown -R www-data:www-data "$TARGET"

nginx -t && systemctl reload nginx
echo "зеркало обновлено: $(git -C "$WORK" rev-parse --short HEAD)"
