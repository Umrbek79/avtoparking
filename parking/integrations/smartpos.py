import json
import logging
import urllib.request
import urllib.error
from django.core.cache import cache
from .base import BaseIntegration

logger = logging.getLogger(__name__)


class SmartPOSIntegration(BaseIntegration):

    def __init__(self, integration):
        super().__init__(integration)
        self._token = None

    def _host(self):
        return self.integration.config.get('host', 'https://api.smartpos.uz').rstrip('/')

    def _cache_key(self):
        return f'smartpos_token_{self.integration.id}'

    def authenticate(self) -> str:
        if self._token:
            return self._token

        cached = cache.get(self._cache_key())
        if cached:
            self._token = cached
            return cached

        payload = json.dumps({
            'username': self.integration.login,
            'password': self.integration.password,
        }).encode()
        req = urllib.request.Request(
            f'{self._host()}/api/login',
            data=payload,
            headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
            method='POST',
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        token = data['access_token']
        self._token = token
        cache.set(self._cache_key(), token, timeout=23 * 3600)
        return token

    def _get_token(self) -> str:
        try:
            return self.authenticate()
        except Exception as e:
            logger.error(f'SmartPOS auth failed for integration {self.integration.id}: {e}')
            raise

    def send_receipt(self, session, payment_type: str) -> str:
        token = self._get_token()
        terminal_sn = self.integration.config.get('terminal_sn', '')
        if not terminal_sn:
            logger.warning(f'SmartPOS integration {self.integration.id}: terminal_sn is not configured')
        unit_id = self.integration.config.get('unit_id', 1)
        amount = round(float(session.calculated_amount or 0), 2)
        forcetoprint = True
        product_name = 'Avtoturagoh xizmatlari'

        payload = json.dumps({
            'terminalSN': terminal_sn,
            'forceToPrint': forcetoprint,
            'totalCost': amount,
            'totalPaid': amount,
            'payments': {payment_type: amount},
            'receiptDetails': [{
                'productName': product_name,
                'vatBarcode': '10199001007000000',
                'unitId': unit_id,
                'price': amount,
                'qty': 1,
                'amount': amount,
                'extraDetail': {},
            }],
        }).encode()

        req = urllib.request.Request(
            f'{self._host()}/api/receipt/send',
            data=payload,
            headers={
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'Authorization': f'Bearer {token}',
            },
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read())
            return data.get('uid', '')
        except urllib.error.HTTPError as e:
            if e.code == 401:
                self._token = None
                cache.delete(self._cache_key())
                logger.warning(f'SmartPOS 401 for integration {self.integration.id}, token invalidated')
            raise
