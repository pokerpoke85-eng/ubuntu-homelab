import json, subprocess, time, urllib.parse, urllib.request

config = {}
with open("/home/kirill/.telegram.env") as f:
    for line in f:
        if "=" in line:
            k, v = line.strip().split("=", 1)
            config[k] = v.strip('"')

TOKEN = config["BOT_TOKEN"]
ALLOWED_CHAT = str(config["CHAT_ID"])
BASE_URL = "https://api." + "telegram.org/bot" + TOKEN

KEYBOARD = json.dumps({
    "keyboard": [
        ["Статус", "Бэкап"],
        ["Контейнеры Docker", "Рестарт Docker"],
        ["Очистка диска", "Службы и SSL"],
        ["Логи сервера", "Защита Fail2ban"]
    ],
    "resize_keyboard": True
})

def send_msg(text):
    data = urllib.parse.urlencode({"chat_id": ALLOWED_CHAT, "text": text[-3900:], "reply_markup": KEYBOARD}).encode()
    urllib.request.urlopen(BASE_URL + "/sendMessage", data=data, timeout=10)

def run_cmd(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT, timeout=60)
    except Exception as e:
        return "Ошибка: " + str(e)
offset = 0
send_msg("Панель управления сервером v2.0 готова!")

while True:
    try:
        res = json.loads(urllib.request.urlopen(f"{BASE_URL}/getUpdates?offset={offset}&timeout=30", timeout=35).read().decode())
        for u in res.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message", {})
            if str(msg.get("chat", {}).get("id", "")) != ALLOWED_CHAT:
                continue
            t = msg.get("text", "").strip()
            if t in ("/status", "Статус"):
                send_msg("Состояние сервера:\n" + run_cmd('uptime && echo "--- RAM ---" && free -h && echo "--- DISK ---" && df -h /'))
            elif t in ("/backup", "Бэкап"):
                send_msg("Запускаю бэкап...")
                run_cmd("/home/kirill/ubuntu-homelab/backup.sh")
                send_msg("Бэкап готов!")
            elif t in ("/docker", "Контейнеры Docker"):
                send_msg("Контейнеры Docker:\n" + run_cmd('docker ps --format "table {{.Names}}\t{{.Status}}"'))
            elif t in ("/restart", "Рестарт Docker"):
                send_msg("Перезапускаю Docker Compose...")
                send_msg(run_cmd("cd /home/kirill/ubuntu-homelab && docker compose up -d --remove-orphans"))
            elif t in ("/clean", "Очистка диска"):
                send_msg("Очистка кэша Docker:\n" + run_cmd("docker system prune -f && df -h /"))
            elif t in ("/services", "Службы и SSL"):
                send_msg("Службы и SSL:\n" + run_cmd('systemctl is-active nginx ssh actions.runner.pokerpoke85-eng-ubuntu-homelab.ubuntu-lab && openssl x509 -enddate -noout -in /etc/nginx/ssl/homelab.crt'))
            elif t in ("/logs", "Логи сервера"):
                send_msg("Свежие логи:\n" + run_cmd('last -n 5 kirill && echo "--- NGINX ---" && tail -n 5 /var/log/nginx/error.log 2>/dev/null'))
            elif t in ("/fail2ban", "Защита Fail2ban"):
                send_msg("Статус Fail2ban:\n" + run_cmd("sudo fail2ban-client status sshd"))
            else:
                send_msg("Выберите кнопку внизу:")
    except Exception:
        time.sleep(5)
