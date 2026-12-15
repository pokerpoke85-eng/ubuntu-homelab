#!/usr/bin/env python3
import os, time, json, subprocess, urllib.request, urllib.parse

env_path = os.path.expanduser("~/.telegram.env")
config = {}
with open(env_path) as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            config[k] = v.strip('"')
TOKEN = config["BOT_TOKEN"]
ALLOWED_CHAT = str(config["CHAT_ID"])
BASE_URL = "https://api.telegram.org/bot" + TOKEN

KEYBOARD = json.dumps({
    "keyboard": [
        ["Статус", "Бэкап"],
        ["Контейнеры Docker"],
        ["Защита Fail2ban"]
    ],
    "resize_keyboard": True
})
def send_msg(text):
    data = urllib.parse.urlencode({"chat_id": ALLOWED_CHAT, "text": text, "reply_markup": KEYBOARD}).encode()
    urllib.request.urlopen(f"{BASE_URL}/sendMessage", data=data, timeout=10)

def run_cmd(cmd):
    return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT)

offset = 0
send_msg("Панель управления сервером готова. Выберите действие на кнопках:")
while True:
    try:
        url = f"{BASE_URL}/getUpdates?offset={offset}&timeout=30"
        res = json.loads(urllib.request.urlopen(url, timeout=35).read().decode())
        for update in res.get("result", []):
            offset = update["update_id"] + 1
            msg = update.get("message", {})
            chat_id = str(msg.get("chat", {}).get("id", ""))
            text = msg.get("text", "").strip()
            if chat_id != ALLOWED_CHAT: continue
            if text in ("/status", "Статус"):
                send_msg(f"Состояние сервера:\n{run_cmd('uptime && free -h && df -h /')}")
            elif text in ("/backup", "Бэкап"):
                send_msg("Запускаю резервное копирование...")
                run_cmd("/home/kirill/backup.sh")
                send_msg("Бэкап готово!")
            elif text in ("/docker", "Контейнеры Docker"):
                send_msg(f"Понтейнеры Docker:\n{run_cmd('docker ps --format "table {{.Names}}\t{{.Status}}"')}")
            elif text in ("/fail2ban", "Защита Fail2ban"):
                send_msg(f"Статус Fail2ban:\n{run_cmd('sudo fail2ban-client status sshd')}")
            else:
                send_msg("Выберите кнопку внизу:")
    except Exception:
        time.sleep(5)
