# Установка на AlmaLinux 8 с нуля

Предполагается: свежий сервер AlmaLinux 8, доступ по SSH под `root` (или через
`sudo`), домен уже указывает на сервер по A-записи. Все команды — от `root`.

Пути ниже используют `/opt/parking` как каталог приложения и системного
пользователя `parking` (не `root`) для systemd-юнитов — в отличие от текущего
прод-сервера (см. `deploy/README.md`), где сервисы вынужденно работают под
`root` из-за pyenv-интерпретатора под `/root`. Здесь Python ставится через
`dnf module` в системный путь, так что этой проблемы нет и можно сразу
использовать непривилегированного пользователя.

## 1. Базовые пакеты и обновление системы

```bash
dnf -y update
dnf -y install epel-release
dnf -y groupinstall "Development Tools"
dnf -y install git curl wget nano firewalld
systemctl enable --now firewalld
```

## 2. Python 3.11

Django 5.1 требует Python ≥ 3.10. AppStream в AlmaLinux 8 даёт 3.11 модулем:

```bash
dnf -y module reset python311
dnf -y module install python311
python3.11 --version   # должно показать 3.11.x
```

## 3. PostgreSQL 15 (репозиторий PGDG, не устаревший AppStream)

```bash
dnf -y install https://download.postgresql.org/pub/repos/yum/reporpms/EL-8-x86_64/pgdg-redhat-repo-latest.noarch.rpm
dnf -y module disable postgresql
dnf -y install postgresql15-server postgresql15

/usr/pgsql-15/bin/postgresql-15-setup initdb
systemctl enable --now postgresql-15
```

Разрешить локальную аутентификацию по паролю — в `/var/lib/pgsql/15/data/pg_hba.conf`
поменять для `127.0.0.1/32` и `::1/128` метод с `ident`/`peer` на `scram-sha-256`,
затем:

```bash
systemctl restart postgresql-15
```

Создать базу и пользователя:

```bash
sudo -u postgres /usr/pgsql-15/bin/psql -c "CREATE DATABASE jarima_maydon;"
sudo -u postgres /usr/pgsql-15/bin/psql -c "CREATE USER parking_user WITH PASSWORD '19790601';"
sudo -u postgres /usr/pgsql-15/bin/psql -c "GRANT ALL PRIVILEGES ON DATABASE jarima_maydon TO parking_user;"
sudo -u postgres /usr/pgsql-15/bin/psql -c "ALTER DATABASE jarima_maydon OWNER TO parking_user;"
```

## 4. Redis

Используется и для Channels (WebSocket), и для Celery, и для кэша Django —
три разных индекса БД внутри одного инстанса (0/1/2, см. `settings.py` и
`settings_production.py`).

```bash
dnf -y module install redis:6
systemctl enable --now redis
redis-cli ping   # PONG
```

По умолчанию Redis слушает только `127.0.0.1` — этого достаточно, наружу
открывать не нужно.

## 5. Nginx

```bash
dnf -y install nginx
systemctl enable --now nginx
```

## 6. Системный пользователь и каталоги приложения

```bash
useradd --system --home-dir /opt/parking --shell /sbin/nologin parking
mkdir -p /opt/parking
chown parking:parking /opt/parking
```

## 7. Код приложения

```bash
cd /opt/parking
sudo -u parking git clone <URL_РЕПОЗИТОРИЯ> app
cd app

sudo python3.11 -m venv venv
sudo venv/bin/pip install --upgrade pip
sudo venv/bin/pip install -r requirements.txt
```

## 8. Файл окружения (секреты, не в git)

```bash
cat > /opt/parking/app/parking.env <<'EOF'
DJANGO_SECRET_KEY=<сгенерировать новый: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())">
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

## 9. Миграции и статика

```bash
cd /opt/parking/app
sudo -u parking env DJANGO_SETTINGS_MODULE=parking_app.settings_production \
    $(grep -v '^#' parking.env | xargs -d '\n') \
    venv/bin/python manage.py migrate

sudo -u parking env DJANGO_SETTINGS_MODULE=parking_app.settings_production \
    venv/bin/python manage.py collectstatic --noinput

sudo -u parking env DJANGO_SETTINGS_MODULE=parking_app.settings_production \
    venv/bin/python manage.py createsuperuser
```

## 10. systemd-юниты

Взять `parking.service` (корень репозитория) и `deploy/parking-celery.service`,
поправить под этот сервер и скопировать:

```bash
# в обоих файлах:
#   User=parking / Group=parking   (вместо root)
#   WorkingDirectory=/opt/parking/app
#   пути в ExecStart -> /opt/parking/app/venv/bin/...
#   EnvironmentFile=-/opt/parking/app/parking.env

cp parking.service /etc/systemd/system/parking.service
cp deploy/parking-celery.service /etc/systemd/system/parking-celery.service

mkdir -p /opt/parking/app/logs
chown parking:parking /opt/parking/app/logs

systemctl daemon-reload
systemctl enable --now parking parking-celery
systemctl status parking parking-celery
```

Логи `parking.service` пишутся в `/www/wwwlogs/...` по умолчанию в шаблоне —
на этом сервере поменять `StandardOutput=`/`StandardError=` на пути внутри
`/opt/parking/app/logs/` или на `journal` (`StandardOutput=journal`).

## 11. Nginx как reverse proxy (с поддержкой WebSocket)

`/etc/nginx/conf.d/parking.conf`:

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

SELinux по умолчанию запрещает Nginx открывать исходящие соединения —
разрешить проксирование на upstream:

```bash
setsebool -P httpd_can_network_connect 1
```

```bash
nginx -t && systemctl reload nginx
```

## 12. Firewalld

```bash
firewall-cmd --permanent --add-service=http
firewall-cmd --permanent --add-service=https
firewall-cmd --reload
```
(Порт 8005 наружу открывать не нужно — только через Nginx.)

## 13. HTTPS (Let's Encrypt)

```bash
dnf -y install python3-certbot-nginx
certbot --nginx -d your-domain.uz -d www.your-domain.uz
```
После получения сертификата `USE_HTTPS=True` в `parking.env` уже стоит —
достаточно перезапустить `parking`:
```bash
systemctl restart parking
```

## 14. Автозакрытие зависших сессий (cron)

```bash
crontab -u parking -e
```
Добавить:
```
*/5 * * * * cd /opt/parking/app && DJANGO_SETTINGS_MODULE=parking_app.settings_production /opt/parking/app/venv/bin/python manage.py auto_close_sessions >> /opt/parking/app/logs/auto_close.log 2>&1
```

## 15. Проверка

```bash
systemctl status parking parking-celery redis postgresql-15 nginx
curl -I http://127.0.0.1:8005/
journalctl -u parking -f
```

- Открыть сайт в браузере, зайти под созданным суперпользователем.
- Проверить, что дашборд открывает WebSocket (`wss://.../ws/exits/`) без ошибок в консоли браузера.
- Отправить тестовый POST на `api/anprdata/` (см. `CAMERA_PARKING_SYSTEM.md`) и убедиться, что сессия создаётся и подтверждение оплаты приходит через Celery (`journalctl -u parking-celery -f`).
