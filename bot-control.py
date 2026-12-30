import json, subprocess, time, urllib.parse, urllib.request
from docx import Document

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
        ["Статус", "Паспорт сервера"],
        ["Контейнеры Docker", "Рестарт Docker"],
        ["Очистка диска", "Службы и SSL"],
        ["Логи сервера", "Защита Fail2ban"],
        ["Бэкап"]
    ],
    "resize_keyboard": True
})

def send_msg(text):
    data = urllib.parse.urlencode({"chat_id": ALLOWED_CHAT, "text": text[-3900:], "reply_markup": KEYBOARD}).encode()
    urllib.request.urlopen(BASE_URL + "/sendMessage", data=data, timeout=10)

def send_doc(filepath, caption=""):
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    with open(filepath, "rb") as f:
        file_data = f.read()
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{ALLOWED_CHAT}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"Passport_Ubuntu_Homelab_v3.docx\"\r\n"
        f"Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document\r\n\r\n"
    ).encode() + file_data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(BASE_URL + "/sendDocument", data=body)
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    urllib.request.urlopen(req, timeout=20)

def run_cmd(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.STDOUT, timeout=60)
    except Exception as e:
        return "Ошибка: " + str(e)
def build_passport():
    doc = Document()
    doc.add_heading("Паспорт учебного сервера: Ubuntu Homelab (v3.0)", 0)
    doc.add_heading("1. Подключение и инфраструктура", level=1)
    doc.add_paragraph("Железо: Apple Mac mini (2009) | ОС: Ubuntu Server 24.04 LTS (mac-homelab)\nSSH: ssh kirill@192.168.1.15 | Охлаждение: mbpfan\nGitHub: https://https://github.com/pokerpoke85-eng/ubuntu-homelab")
    doc.add_heading("2. Сетевые порты и сервисы", level=1)
    doc.add_paragraph("22 (SSH) | 80 (Nginx HTTP -> HTTPS) | 443 (Nginx HTTPS Reverse Proxy: /portainer/ и /grafana/) | 8081 (compose-web) | 9000 (Portainer)")
    doc.add_heading("3. Стек мониторинга, безопасности и CI/CD", level=1)
    doc.add_paragraph("- Auto-Healing: service-health.sh в cron (каждые 5 мин)\n- Мониторинг: Prometheus + Grafana + Node Exporter + cAdvisor\n- CI/CD: Self-Hosted GitHub Actions Runner (systemd) + .github/workflows/deploy.yml\n- Безопасность: UFW, Fail2ban, Self-Signed SSL, секреты в ~/.telegram.env")
    doc.add_heading("4. Живой срез состояния сервера на момент выгрузки", level=1)
    doc.add_paragraph(run_cmd('uptime && echo "--- DISK ---" && df -h / && echo "--- DOCKER ---" && docker ps --format "table {{.Names}}\t{{.Status}}"'))
    path = "/tmp/Passport_Ubuntu_Homelab_v3.docx"
    doc.save(path)
    return path

offset = 0
send_msg("Панель управления сервером v3.0 готова! Добавлена выгрузка Word-паспорта.")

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
            elif t in ("/passport", "Паспорт сервера"):
                send_msg("Собираю актуальный Word-паспорт сервера...")
                p = build_passport()
                send_doc(p, "Актуальный паспорт сервера v3.0 со свежими метриками!")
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
                send_msg("Службы и SSL:\n" + run_cmd('systemctl is-active nginx ssh homelab-bot actions.runner.pokerpoke85-eng-ubuntu-homelab.ubuntu-lab && openssl x509 -enddate -noout -in /etc/nginx/ssl/homelab.crt'))
            elif t in ("/logs", "Логи сервера"):
                send_msg("Свежие логи:\n" + run_cmd('journalctl -u ssh -n 6 --no-pager && echo "--- NGINX ---" && tail -n 5 /var/log/nginx/error.log 2>/dev/null || true || true'))
            elif t in ("/fail2ban", "Защита Fail2ban"):
                send_msg("Статус Fail2ban:\n" + run_cmd("sudo fail2ban-client status sshd"))
            else:
                send_msg("Выберите кнопку внизу:")
    except Exception:
        time.sleep(5)
