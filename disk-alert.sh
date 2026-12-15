#!/bin/bash
[ -f "$HOME/.telegram.env" ] && source "$HOME/.telegram.env" || exit 1
THRESHOLD=${1:-80}
USAGE=$(df / | awk 'NR==2 {print $5}' | tr -d '%')
HOST_NAME=$(hostname)
if [ "$USAGE" -ge "$THRESHOLD" ]; then
TEXT="WARNING Disk Alert on $HOST_NAME: root partition is ${USAGE}% full (limit: ${THRESHOLD}%)"
API_HOST="api.telegram.org"
URL="https://${API_HOST}/bot${BOT_TOKEN}/sendMessage"
curl -s -X POST "$URL" -d chat_id="$CHAT_ID" --data-urlencode "text=$TEXT" > /dev/null
fi
