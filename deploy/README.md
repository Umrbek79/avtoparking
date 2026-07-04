# Deploy notes

## Celery worker (auto-confirm exit payments)

1. Copy `parking-celery.service` to `/etc/systemd/system/parking-celery.service` on the server.
2. Edit `User=`, `WorkingDirectory=`, and `ExecStart=` to match the actual deploy path and venv.
3. `sudo systemctl daemon-reload`
4. `sudo systemctl enable --now parking-celery`
5. `sudo systemctl status parking-celery` to confirm it's running.

Redis must already be running and reachable at the `CELERY_BROKER_URL` configured in
`parking_app/settings.py` (`redis://127.0.0.1:6379/1` by default — DB index 1, separate
from the Channels layer which uses DB index 0).
