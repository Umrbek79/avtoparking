# Deploy notes

## Celery worker (auto-confirm exit payments)

1. Copy `parking-celery.service` to `/etc/systemd/system/parking-celery.service` on the server.
2. Edit `User=`/`Group=`, `WorkingDirectory=`, and `ExecStart=` to match the actual deploy
   path and venv. **`User=` must be able to execute the venv's Python.** If the venv's
   `bin/python` is a symlink into a pyenv install under `/root` (as on this project's
   server — `/root` is mode `750`, unreadable by other users), the worker must run as
   `root`, matching whatever user owns `parking.service` (the main app) and its venv —
   a less-privileged user will fail with `status=203/EXEC: Permission denied` even
   though the file itself looks executable, because it can't traverse into `/root` to
   reach the real interpreter. If your venv uses a system-wide Python instead (not one
   installed under a user's home directory), a less-privileged user like `www-data`
   works fine.
3. **Point the worker at production settings.** `parking_app/celery.py` defaults
   `DJANGO_SETTINGS_MODULE` to `parking_app.settings` (dev). In production this
   must be `parking_app.settings_production`,
   otherwise the worker silently runs with dev settings (e.g. `DEBUG=True`,
   dev `SECRET_KEY`). Set it via the `Environment=` line already present in
   `parking-celery.service`, or via an `EnvironmentFile=` pointing at a
   server-local env file.
4. `sudo systemctl daemon-reload`
5. `sudo systemctl enable --now parking-celery`
6. `sudo systemctl status parking-celery` to confirm it's running.

Redis must already be running and reachable at the `CELERY_BROKER_URL` configured in
`parking_app/settings.py` (`redis://127.0.0.1:6379/2` by default — DB index 2, separate
from the Channels layer (DB index 0) and the production Django cache (DB index 1,
see `settings_production.py`). Celery must not share a DB with the cache, since
`cache.clear()` FLUSHDBs the whole logical database and would wipe pending broker
messages too.