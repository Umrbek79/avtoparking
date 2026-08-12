from celery import shared_task
from .models import ParkingSession
from .payment_confirmation import confirm_session_payment


@shared_task
def debug_task():
    """Infra smoke test — confirms Celery app + task discovery are wired up."""
    return 'pong'


@shared_task(bind=True, max_retries=3, default_retry_delay=5)
def auto_confirm_exit_payment(self, session_id):
    """
    Авто-подтверждает оплату выезда, если оператор не подтвердил её вручную
    за ParkingSettings.exit_window_seconds секунд. Планируется из handle_exit
    (views.py) через apply_async(countdown=...). Идемпотентна: если сессия уже
    CONFIRMED (ручное подтверждение успело раньше), просто ничего не делает.
    """
    try:
        session = ParkingSession.objects.filter(pk=session_id).first()
    except Exception as exc:
        raise self.retry(exc=exc)

    if not session or session.payment_status != 'PENDING':
        return

    settings_obj = getattr(session.parking, 'settings', None)
    manual_close = settings_obj.exit_manual_close if settings_obj else False
    if manual_close:
        return

    payment_type = 'CASH' if (settings_obj and settings_obj.print_receipt) else None
    confirm_session_payment(session, payment_type=payment_type, user=None)
