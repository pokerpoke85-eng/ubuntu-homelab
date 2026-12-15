#!/bin/bash
[ -f "$HOME/.telegram.env" ] && source "$HOME/.telegram.env" || exit 1
USER_NAME=$(whoami)
HOST_NAME=$(hostname)
CLIENT_IP=$(echo $SSH_CONNECTION | awk '{print $1}')
DATE_TIME=$(date "+%Y-%m-%d %H:%M:%S")
TEXT="SSH Login: $USER_NAME@$HOST_NAME | IP: ${CLIENT_IP:-local} | Time: $DATE_TIME"
API_HOST="api.telegram.org"
URL="https://${API_HOST}/bot${BOT_TOKEN}/sendMessage"
curl -s -X POST "$URL" -d chat_id="$CHAT_ID" --data-urlencode "text=$TEXT" > /dev/null
