# Установка на Debian с нуля

Рассчитано на Debian 12 (bookworm) или новее, вход под `root` по SSH (что и
происходит на текущем сервере — `sudo` там не установлен, поэтому все команды
ниже написаны без `sudo`; если работаешь под обычным пользователем, поставь
`apt install sudo` и добавляй `sudo` перед каждой командой сам).

Каталог приложения — `/opt/parking/app`, системный пользователь — `parking`
(не `root`) для systemd-юнитов. Домен уже должен указывать на сервер (A-запись).

## 1. Базовые пакеты

```bash
apt update && apt -y upgrade
apt -y install git curl wget build-essential ufw
ufw allow OpenSSH
ufw --force enable
```

## 2. Python

Debian 12 идёт с Python 3.11 из коробки — этого достаточно (Django 5.1 требует ≥ 3.10):

```bash
apt -y install python3 python3-venv python3-dev python3-pip
python3 --version   # 3.11.x
```

## 3. PostgreSQL

```bash
apt -y install postgresql postgresql-contrib
systemctl enable --now postgresql
```

Создать базу и пользователя (как root, через `su` — см. пояснение выше про `sudo`):

```bash
su postgres -c "psql -c \"CREATE DATABASE jarima_maydon;\""
su postgres -c "psql -c \"CREATE USER parking_user WITH PASSWORD '19790601';\""
su postgres -c "psql -c \"GRANT ALL PRIVILEGES ON DATABASE jarima_maydon TO parking_user;\""
su postgres -c "psql -c \"ALTER DATABASE jarima_maydon OWNER TO parking_user;\""
```

По умолчанию Debian настраивает `peer`-аутентификацию для локальных
Unix-сокетов и `scram-sha-256` для TCP/`md5` — паролем через `localhost`
(`DB_HOST=localhost` в env-файле, см. ниже) подключение уже будет просить
пароль корректно, менять `pg_hba.conf` не требуется.

## 4. Redis

```bash
apt -y install redis-server
systemctl enable --now redis-server
redis-cli ping   # PONG
```

Слушает `127.0.0.1` по умолчанию — наружу не открываем. Используется тремя
разными БД-индексами: 0 — Channels (WebSocket), 1 — кэш Django (prod), 2 —
Celery-брокер (см. `settings.py` / `settings_production.py`).

## 5. Nginx

```bash
apt -y install nginx
systemctl enable --now nginx
```

## 6. Системный пользователь и код приложения

```bash
useradd --system --home-dir /opt/parking --shell /usr/sbin/nologin parking
mkdir -p /opt/parking
chown parking:parking /opt/parking

cd /opt/parking
su parking -c "git clone <URL_РЕПОЗИТОРИЯ> app"
cd app

su parking -c "python3 -m venv venv"
su parking -c "venv/bin/pip install --upgrade pip"
su parking -c "venv/bin/pip install -r requirements.txt"
```

## 7. Файл окружения (секреты, не коммитить)

```bash
cat > /opt/parking/app/parking.env <<'EOF'
DJANGO_SECRET_KEY=<сгенерировать: venv/bin/python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())">
USE_HTTPS=True
DB_NAME=jarima_maydon
DB_USER=parking_user
DB_PASSWORD=CHANGE_ME
DB_HOST=localhost
DB_PORT=5432
EOF
chown parking:parking /opt/parking/app/parking.env
chmod 600 /opt/parking/app/parking.env
```

## 8. Миграции, статика, суперпользователь

```bash
su parking -c '
  cd /opt/parking/app
  set -a; source parking.env; set +a
  export DJANGO_SETTINGS_MODULE=parking_app.settings_production
  venv/bin/python manage.py migrate
  venv/bin/python manage.py collectstatic --noinput
  venv/bin/python manage.py createsuperuser
'
```

## 9. systemd-юниты

Взять `parking.service` (корень репозитория) и `deploy/parking-celery.service`,
поправить:
- `User=parking` / `Group=parking` (вместо `root`)
- `WorkingDirectory=/opt/parking/app`
- пути в `ExecStart=` → `/opt/parking/app/venv/bin/...`
- `EnvironmentFile=-/opt/parking/app/parking.env` (уже так в шаблоне)
- `StandardOutput=`/`StandardError=` → или `journal`, или пути внутри `/opt/parking/app/logs/`

```bash
mkdir -p /opt/parking/app/logs
chown parking:parking /opt/parking/app/logs

cp parking.service /etc/systemd/system/parking.service
cp deploy/parking-celery.service /etc/systemd/system/parking-celery.service

systemctl daemon-reload
systemctl enable --now parking parking-celery
systemctl status parking parking-celery
```

## 10. Nginx reverse proxy (с WebSocket)

`/etc/nginx/sites-available/parking`:

```nginx
server {
    listen 80;
    server_name your-domain.uz www.your-domain.uz;

    location /static/ {
        alias /opt/parking/app/static/;
    }
    location /media/ {
        alias /opt/parking/app/media/;
    }

    location /ws/ {
        proxy_pass http://127.0.0.1:8005;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 3600s;
    }

    location / {
        proxy_pass http://127.0.0.1:8005;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
ln -s /etc/nginx/sites-available/parking /etc/nginx/sites-enabled/parking
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx
```

Debian по умолчанию без SELinux — доп. разрешений вроде `httpd_can_network_connect`
(как в варианте для AlmaLinux) не требуется.

## 11. Firewall (ufw)

```bash
ufw allow 'Nginx Full'
ufw status
```
(Порт 8005 наружу не открываем — только через Nginx.)

## 12. HTTPS (Let's Encrypt)

```bash
apt -y install certbot python3-certbot-nginx
certbot --nginx -d your-domain.uz -d www.your-domain.uz
systemctl restart parking
```

## 13. Автозакрытие зависших сессий (cron)

```bash
crontab -u parking -e
```
Добавить:
```
*/5 * * * * cd /opt/parking/app && set -a && . /opt/parking/app/parking.env && set +a && DJANGO_SETTINGS_MODULE=parking_app.settings_production /opt/parking/app/venv/bin/python manage.py auto_close_sessions >> /opt/parking/app/logs/auto_close.log 2>&1
```

## 14. Проверка

```bash
systemctl status parking parking-celery redis-server postgresql nginx
curl -I http://127.0.0.1:8005/
journalctl -u parking -f
journalctl -u parking-celery -f
```

- Открыть сайт в браузере, залогиниться под созданным суперпользователем.
- Проверить, что дашборд открывает `wss://.../ws/exits/` без ошибок в консоли браузера.
- Отправить тестовый POST на `api/anprdata/` (см. `CAMERA_PARKING_SYSTEM.md`) — сессия должна создаться, а подтверждение оплаты пройти через Celery.

## Если переносишь данные со старого SQLite-сервера

См. раздел «Migrating from SQLite to PostgreSQL» в `PRODUCTION_DEPLOYMENT.md` —
там же команды `dumpdata`/`loaddata`. Если это чистый новый сервер без старых
данных — просто `migrate` на пустую базу, дамп не нужен.
