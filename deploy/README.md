# Deploy notes

## Celery worker (auto-confirm exit payments)

1. Copy `parking-celery.service` to `/etc/systemd/system/parking-celery.service` on the server.
2. Edit `User=`, `WorkingDirectory=`, and `ExecStart=` to match the actual deploy path and venv.
3. **Point the worker at production settings.** `parking_app/celery.py` defaults
   `DJANGO_SETTINGS_MODULE` to `parking_app.settings` (dev). In production this
   must be `parking_app.settings_production`,
   otherwise the worker silently runs with dev settings (e.g. `DEBUG=True`,
   dev `SECRET_KEY`). Set it via an `Environment=` line in the unit file
   (already present, commented out, in `parking-celery.service` — uncomment
   it) or via an `EnvironmentFile=` pointing at a server-local env file.
4. `sudo systemctl daemon-reload`
5. `sudo systemctl enable --now parking-celery`
6. `sudo systemctl status parking-celery` to confirm it's running.

Redis must already be running and reachable at the `CELERY_BROKER_URL` configured in
`parking_app/settings.py` (`redis://127.0.0.1:6379/2` by default — DB index 2, separate
from the Channels layer (DB index 0) and the production Django cache (DB index 1,
see `settings_production.py`). Celery must not share a DB with the cache, since
`cache.clear()` FLUSHDBs the whole logical database and would wipe pending broker
messages too.
