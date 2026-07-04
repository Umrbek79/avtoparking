import logging

from django.core.cache import cache
from django.utils import timezone

from .models import ParkingSession

logger = logging.getLogger(__name__)


def confirm_session_payment(session, payment_type=None, user=None):
    """
    Подтверждает оплату сессии выезда. Идемпотентна: повторный вызов на уже
    подтверждённой сессии не меняет payment_type/payment_confirmed_*, только
    шлёт WebSocket-уведомление повторно.

    Используется и HTTP-эндпоинтом confirm_payment (views.py), и Celery-задачей
    auto_confirm_exit_payment (tasks.py) — единая точка бизнес-логики, чтобы
    фискализация через ККМ и правила payment_type не расходились между ними.

    Returns: (session, fiscal_warning: str | None)
    """
    from .views import broadcast_exit_payment_update

    if session.payment_status == 'CONFIRMED':
        broadcast_exit_payment_update(session)
        return session, None

    # Atomically claim the confirmation: only the caller whose UPDATE actually
    # matches a still-PENDING row proceeds. This closes the check-then-act race
    # between the manual HTTP confirm and the Celery auto-confirm task landing
    # within milliseconds of each other — both might see payment_status ==
    # 'PENDING' on their initial read, but only one of them can win the
    # conditional UPDATE below.
    claimed = ParkingSession.objects.filter(
        pk=session.pk, payment_status='PENDING'
    ).update(
        payment_status='CONFIRMED',
        payment_confirmed_at=timezone.now(),
        payment_confirmed_by=user,
        **({'payment_type': payment_type} if payment_type else {}),
    )
    session.refresh_from_db()

    if not claimed:
        # Someone else confirmed it between our check and our update — no-op.
        broadcast_exit_payment_update(session)
        return session, None

    broadcast_exit_payment_update(session)

    fiscal_warning = None
    if payment_type:
        settings_obj = getattr(session.parking, 'settings', None)
        if settings_obj and settings_obj.receipt_device == 'KKM':
            from .integrations.factory import get_integrations
            integrations = get_integrations(session.parking)
            if not integrations:
                fiscal_warning = 'Кассовый аппарат (ККМ) не настроен для этой парковки — чек не отправлен'
                logger.warning(
                    f'No active KKM integration for parking {session.parking_id}, session {session.id}'
                )
            for integration in integrations:
                try:
                    uid = integration.send_receipt(session, payment_type)
                    if uid:
                        session.receipt_uid = uid
                        session.save(update_fields=['receipt_uid'])
                except Exception as e:
                    fiscal_warning = 'Не удалось отправить чек на кассовый аппарат (ККМ)'
                    logger.error(
                        f'Integration {integration.__class__.__name__} failed for session {session.id}: {e}'
                    )

    if session.entry_time and session.calculated_amount and session.calculated_amount > 0:
        rv_key = f'paid_today_{session.parking_id}_{session.nomer.upper()}_{session.entry_time.date()}'
        cache.set(rv_key, True, 300)

    return session, fiscal_warning
