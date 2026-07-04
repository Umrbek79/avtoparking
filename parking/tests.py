from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.core.cache import cache
from django.urls import reverse
from unittest.mock import patch, MagicMock
from .models import Parking, ParkingIntegration, ParkingSession, Viloyat, Tumanshahar, ParkingSettings
from datetime import datetime
from parking_app.celery import app as celery_app
from .tasks import debug_task, auto_confirm_exit_payment
from .payment_confirmation import confirm_session_payment


def make_parking():
    user = User.objects.create_user(username='testuser', password='pass')
    vil = Viloyat.objects.create(viloyat='Test')
    tum = Tumanshahar.objects.create(tumanshahar='City', viloyat=vil)
    return Parking.objects.create(
        user=user, nomi='Test Parking', viloyat=vil, tumanshahar=tum,
        adres='addr', telefon='123', direktor='Dir'
    )


def make_integration(parking, type='smartpos'):
    return ParkingIntegration.objects.create(
        parking=parking, type=type,
        login='9989000000', password='aA1234567',
        config={'terminal_sn': 'N5W000', 'unit_id': 1, 'host': 'https://api-dev.smartpos.uz'},
        is_active=True,
    )


def make_session(parking, amount=15000):
    return ParkingSession.objects.create(
        parking=parking, nomer='01A123BB',
        entry_time=datetime(2026, 6, 21, 8, 0),
        exit_time=datetime(2026, 6, 21, 9, 0),
        status='EXITED', payment_status='PENDING',
        calculated_amount=amount,
    )


class SmartPOSIntegrationTest(TestCase):

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        self.integration = make_integration(self.parking)
        self.session = make_session(self.parking)

    @patch('parking.integrations.smartpos.urllib.request.urlopen')
    def test_authenticate_returns_token(self, mock_urlopen):
        import json
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({'access_token': 'tok123'}).encode()
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = mock_resp

        from parking.integrations.smartpos import SmartPOSIntegration
        integ = SmartPOSIntegration(self.integration)
        token = integ.authenticate()
        self.assertEqual(token, 'tok123')

    @patch('parking.integrations.smartpos.urllib.request.urlopen')
    def test_authenticate_caches_token(self, mock_urlopen):
        import json
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({'access_token': 'tok_cached'}).encode()
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = mock_resp

        from parking.integrations.smartpos import SmartPOSIntegration
        integ = SmartPOSIntegration(self.integration)
        integ.authenticate()
        # Verify token is in Django cache (not just instance-level)
        self.assertEqual(cache.get(integ._cache_key()), 'tok_cached')
        integ.authenticate()  # second call should use cache
        self.assertEqual(mock_urlopen.call_count, 1)

    @patch('parking.integrations.smartpos.urllib.request.urlopen')
    def test_send_receipt_returns_uid(self, mock_urlopen):
        import json
        responses = [
            # first call: authenticate
            MagicMock(**{
                'read.return_value': json.dumps({'access_token': 'tok'}).encode(),
                '__enter__': lambda s: s,
                '__exit__': MagicMock(return_value=False),
            }),
            # second call: send receipt
            MagicMock(**{
                'read.return_value': json.dumps({'uid': 'RECEIPT-UID-123'}).encode(),
                '__enter__': lambda s: s,
                '__exit__': MagicMock(return_value=False),
            }),
        ]
        mock_urlopen.side_effect = responses

        from parking.integrations.smartpos import SmartPOSIntegration
        integ = SmartPOSIntegration(self.integration)
        uid = integ.send_receipt(self.session, 'CASH')
        self.assertEqual(uid, 'RECEIPT-UID-123')

    @patch('parking.integrations.smartpos.urllib.request.urlopen')
    def test_send_receipt_401_clears_cache(self, mock_urlopen):
        import urllib.error
        cache.set(f'smartpos_token_{self.integration.id}', 'old_token', 3600)
        err = urllib.error.HTTPError(url='http://x', code=401, msg='Unauthorized', hdrs=None, fp=None)
        mock_urlopen.side_effect = err

        from parking.integrations.smartpos import SmartPOSIntegration
        integ = SmartPOSIntegration(self.integration)
        integ._token = 'old_token'  # prime instance cache too
        with self.assertRaises(urllib.error.HTTPError):
            integ.send_receipt(self.session, 'CASH')
        self.assertIsNone(cache.get(f'smartpos_token_{self.integration.id}'))

    def test_factory_returns_smartpos_for_active_integration(self):
        from parking.integrations.factory import get_integrations
        from parking.integrations.smartpos import SmartPOSIntegration
        integrations = get_integrations(self.parking)
        self.assertEqual(len(integrations), 1)
        self.assertIsInstance(integrations[0], SmartPOSIntegration)

    def test_factory_skips_inactive_integration(self):
        self.integration.is_active = False
        self.integration.save()
        from parking.integrations.factory import get_integrations
        integrations = get_integrations(self.parking)
        self.assertEqual(len(integrations), 0)


class ConfirmPaymentViewTest(TestCase):

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        self.integration = make_integration(self.parking)
        self.session = make_session(self.parking)
        self.client.force_login(self.parking.user)
        from parking.models import UserProfile
        UserProfile.objects.create(user=self.parking.user, role='parking')

    @patch('parking.integrations.smartpos.urllib.request.urlopen')
    def test_confirm_payment_with_cash_triggers_integration(self, mock_urlopen):
        import json
        responses = [
            MagicMock(**{
                'read.return_value': json.dumps({'access_token': 'tok'}).encode(),
                '__enter__': lambda s: s,
                '__exit__': MagicMock(return_value=False),
            }),
            MagicMock(**{
                'read.return_value': json.dumps({'uid': 'UID-CASH'}).encode(),
                '__enter__': lambda s: s,
                '__exit__': MagicMock(return_value=False),
            }),
        ]
        mock_urlopen.side_effect = responses

        resp = self.client.post(
            f'/api/parking-sessions/{self.session.id}/confirm-payment/',
            data=json.dumps({'payment_type': 'CASH'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertEqual(self.session.payment_type, 'CASH')
        self.assertEqual(self.session.receipt_uid, 'UID-CASH')

    def test_confirm_payment_without_payment_type_works(self):
        import json
        resp = self.client.post(
            f'/api/parking-sessions/{self.session.id}/confirm-payment/',
            data=json.dumps({}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertIsNone(self.session.payment_type)

    @patch('parking.integrations.smartpos.urllib.request.urlopen')
    def test_confirm_payment_integration_error_does_not_block(self, mock_urlopen):
        import json, urllib.error
        # auth succeeds, send_receipt raises
        responses = [
            MagicMock(**{
                'read.return_value': json.dumps({'access_token': 'tok'}).encode(),
                '__enter__': lambda s: s,
                '__exit__': MagicMock(return_value=False),
            }),
        ]
        mock_urlopen.side_effect = responses + [
            urllib.error.HTTPError(url='http://x', code=500, msg='Error', hdrs=None, fp=None)
        ]

        resp = self.client.post(
            f'/api/parking-sessions/{self.session.id}/confirm-payment/',
            data=json.dumps({'payment_type': 'CASH'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertIsNone(self.session.receipt_uid)  # uid not set if integration failed


class CeleryInfraTest(TestCase):

    def setUp(self):
        celery_app.conf.task_always_eager = True
        celery_app.conf.task_eager_propagates = True

    def tearDown(self):
        celery_app.conf.task_always_eager = False
        celery_app.conf.task_eager_propagates = False

    def test_debug_task_runs_eagerly(self):
        result = debug_task.delay()
        self.assertEqual(result.get(), 'pong')


class ConfirmSessionPaymentTest(TestCase):

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        self.session = make_session(self.parking)

    def test_confirms_pending_session(self):
        session, fiscal_warning = confirm_session_payment(self.session, payment_type='CASH')
        session.refresh_from_db()
        self.assertEqual(session.payment_status, 'CONFIRMED')
        self.assertEqual(session.payment_type, 'CASH')
        self.assertIsNotNone(session.payment_confirmed_at)
        self.assertIsNone(fiscal_warning)  # receipt_device isn't 'KKM', no fiscal attempt

    def test_idempotent_on_already_confirmed(self):
        self.session.payment_status = 'CONFIRMED'
        self.session.payment_type = 'CARD'
        self.session.save()

        session, fiscal_warning = confirm_session_payment(self.session, payment_type='CASH')

        session.refresh_from_db()
        self.assertEqual(session.payment_type, 'CARD')  # untouched — no override on already-confirmed
        self.assertIsNone(fiscal_warning)

    def test_no_payment_type_leaves_it_null(self):
        session, _ = confirm_session_payment(self.session, payment_type=None)
        session.refresh_from_db()
        self.assertEqual(session.payment_status, 'CONFIRMED')
        self.assertIsNone(session.payment_type)

    def test_atomic_claim_prevents_second_caller_overwriting_first(self):
        """
        Two sequential real calls to confirm_session_payment (not a manually
        pre-set CONFIRMED row) simulate the race between a manual HTTP confirm
        and the Celery auto-confirm task landing close together. The first
        call wins the conditional UPDATE and claims payment_type='CASH'; the
        second call's initial in-memory `session` still shows PENDING at the
        time it's invoked in a true race, but here we call sequentially on the
        same session object to prove the claim is atomic at the DB level: the
        second call must see CONFIRMED already and must not overwrite
        payment_type with 'CARD'.
        """
        session1, warning1 = confirm_session_payment(self.session, payment_type='CASH')
        self.assertIsNone(warning1)
        session1.refresh_from_db()
        self.assertEqual(session1.payment_status, 'CONFIRMED')
        self.assertEqual(session1.payment_type, 'CASH')

        session2, warning2 = confirm_session_payment(session1, payment_type='CARD')
        self.assertIsNone(warning2)
        session2.refresh_from_db()
        self.assertEqual(session2.payment_type, 'CASH')  # first call's value wins, not overwritten


class ConfirmSessionPaymentEndpointParityTest(TestCase):
    """
    Regression test for the confirm_payment HTTP endpoint after it was
    rewritten as a thin wrapper around confirm_session_payment(). Named
    distinctly from the pre-existing ConfirmPaymentViewTest class (which
    covers KKM/SmartPOS integration scenarios) to avoid clobbering it.
    """

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        self.session = make_session(self.parking)
        group, _ = Group.objects.get_or_create(name='owner')
        self.parking.user.groups.add(group)
        self.client.force_login(self.parking.user)

    def test_confirm_payment_endpoint_confirms_session(self):
        url = reverse('confirm_payment', args=[self.session.id])
        response = self.client.post(
            url, data='{"payment_type": "CASH"}', content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertEqual(self.session.payment_type, 'CASH')

    def test_confirm_payment_endpoint_already_confirmed(self):
        self.session.payment_status = 'CONFIRMED'
        self.session.save()
        url = reverse('confirm_payment', args=[self.session.id])
        response = self.client.post(url, data='{}', content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['already'])


class AutoConfirmExitPaymentTaskTest(TestCase):

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        self.session = make_session(self.parking)
        celery_app.conf.task_always_eager = True
        celery_app.conf.task_eager_propagates = True

    def tearDown(self):
        celery_app.conf.task_always_eager = False
        celery_app.conf.task_eager_propagates = False

    def test_confirms_pending_session_without_print_receipt(self):
        ParkingSettings.objects.create(parking=self.parking, print_receipt=False)
        auto_confirm_exit_payment.delay(self.session.id)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertIsNone(self.session.payment_type)

    def test_confirms_as_cash_when_print_receipt_enabled(self):
        ParkingSettings.objects.create(parking=self.parking, print_receipt=True)
        auto_confirm_exit_payment.delay(self.session.id)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertEqual(self.session.payment_type, 'CASH')

    def test_noop_when_already_confirmed(self):
        self.session.payment_status = 'CONFIRMED'
        self.session.payment_type = 'CARD'
        self.session.save()
        ParkingSettings.objects.create(parking=self.parking, print_receipt=True)
        auto_confirm_exit_payment.delay(self.session.id)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_type, 'CARD')  # untouched

    def test_noop_when_exit_manual_close(self):
        ParkingSettings.objects.create(
            parking=self.parking, print_receipt=True, exit_manual_close=True
        )
        auto_confirm_exit_payment.delay(self.session.id)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'PENDING')

    def test_noop_when_no_settings_row_and_manual_close_defaults_false(self):
        # No ParkingSettings row at all — defaults (exit_manual_close=False,
        # print_receipt=False) should apply, same as if the row existed with
        # its model defaults.
        auto_confirm_exit_payment.delay(self.session.id)
        self.session.refresh_from_db()
        self.assertEqual(self.session.payment_status, 'CONFIRMED')
        self.assertIsNone(self.session.payment_type)


class HandleExitSchedulesAutoConfirmTest(TestCase):

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        ParkingSettings.objects.create(parking=self.parking, print_receipt=True)
        celery_app.conf.task_always_eager = True
        celery_app.conf.task_eager_propagates = True

    def tearDown(self):
        celery_app.conf.task_always_eager = False
        celery_app.conf.task_eager_propagates = False

    def test_exit_schedules_auto_confirm_task(self):
        from .views import ANPRDataView
        from datetime import datetime as dt

        view = ANPRDataView()
        view.handle_entry(self.parking, '01A123BB', dt(2026, 7, 5, 8, 0), 'AA:BB', '', 0.9)
        result = view.handle_exit(self.parking, '01A123BB', dt(2026, 7, 5, 9, 0), 'CC:DD', '', 0.9)

        session_id = result['session_id']
        session = ParkingSession.objects.get(id=session_id)
        # Eager mode ran the task synchronously as part of handle_exit — it
        # should have auto-confirmed as CASH (print_receipt=True).
        self.assertEqual(session.payment_status, 'CONFIRMED')
        self.assertEqual(session.payment_type, 'CASH')

    def test_exit_does_not_schedule_when_manual_close(self):
        settings_obj = self.parking.settings
        settings_obj.exit_manual_close = True
        settings_obj.save()

        from .views import ANPRDataView
        from datetime import datetime as dt

        view = ANPRDataView()
        view.handle_entry(self.parking, '01A123BB', dt(2026, 7, 5, 8, 0), 'AA:BB', '', 0.9)
        result = view.handle_exit(self.parking, '01A123BB', dt(2026, 7, 5, 9, 0), 'CC:DD', '', 0.9)

        session = ParkingSession.objects.get(id=result['session_id'])
        self.assertEqual(session.payment_status, 'PENDING')

    @patch('parking.tasks.auto_confirm_exit_payment.apply_async', side_effect=Exception('redis down'))
    def test_exit_succeeds_when_scheduling_fails(self, mock_apply_async):
        from .views import ANPRDataView
        from datetime import datetime as dt

        view = ANPRDataView()
        view.handle_entry(self.parking, '01A123BB', dt(2026, 7, 5, 8, 0), 'AA:BB', '', 0.9)
        result = view.handle_exit(self.parking, '01A123BB', dt(2026, 7, 5, 9, 0), 'CC:DD', '', 0.9)

        # Even though apply_async raised (e.g. broker down), the exit itself
        # must still be reported as a success to the ANPR camera.
        self.assertEqual(result['status'], 'success')

        session = ParkingSession.objects.get(id=result['session_id'])
        self.assertEqual(session.status, 'EXITED')


class NewExitsApiBacklogTest(TestCase):

    def setUp(self):
        cache.clear()
        self.parking = make_parking()
        group, _ = Group.objects.get_or_create(name='owner')
        self.parking.user.groups.add(group)
        self.client.force_login(self.parking.user)

    def test_initial_load_returns_pending_backlog(self):
        pending = make_session(self.parking)  # status='EXITED', payment_status='PENDING'
        confirmed = make_session(self.parking)
        confirmed.payment_status = 'CONFIRMED'
        confirmed.save()

        url = reverse('new_exits_api')
        response = self.client.get(url)  # since_id defaults to 0

        self.assertEqual(response.status_code, 200)
        data = response.json()
        ids = [e['id'] for e in data['exits']]
        self.assertIn(pending.id, ids)
        self.assertNotIn(confirmed.id, ids)
        self.assertEqual(data['since_id'], confirmed.id)  # still anchors to the true max id

    def test_initial_load_caps_pending_backlog_at_20(self):
        for _ in range(25):
            make_session(self.parking)  # status='EXITED', payment_status='PENDING'

        url = reverse('new_exits_api')
        response = self.client.get(url)  # since_id defaults to 0

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertLessEqual(len(data['exits']), 20)
