#!/bin/bash
source /home/kirill/.telegram.env
HOSTNAME=$(hostname)
send_tg() {
    curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" -d chat_id="${CHAT_ID}" -d text="$1" -d parse_mode="HTML" > /dev/null
}
for PORT in 80 8081; do
    �    STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:${PORT})
    if [ "$STATUS" != "200" ]; then
        send_tg "⚠ <b>[${HOSTNAME}]</b> Порт <b>${PORT}</b> не отвечает (код: ${STATUS}). Перезапускаю..."
        cd /home/kirill/ubuntu-homelab && docker compose up -d
        sleep 3
        NEW_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:${PORT})
        if [ "$NEW_STATUS" == "200" ]; then
            send_tg "✅ <b>[${HOSTNAME}]</b> Порт <b>${PORT}</b> успешно восстановлен!"
        else
            send_tg "🚨 <b>[${HOSTNAME}]</b> ОШИБКА: Порт <b>${PORT}</b> недоступен!"
        fi
    fi
done
for CONTAINER in portainer compose-web; do
    if ! docker ps --format '{{.Names}}' | grep -qx "$CONTAINER"; then
        send_tg "⚠ <b>[${HOSTNAME}]</b> Контейнер <b>${CONTAINER}</b> упал! Поднимаю..."
        cd /home/kirill/ubuntu-homelab && docker compose up -d
        sleep 3
        if docker ps --format '{{.Names}}' | grep -qx "$CONTAINER"; then
            send_tg "✅ <b>[${HOSTNAME}]</b> Контейнер <b>${CONTAINER}</b> снова работает."
        else
            send_tg "🚨 <b>[${HOSTNAME}]</b> Не удалось запустить <b>${CONTAINER}</b>!"
        fi
    fi
done
