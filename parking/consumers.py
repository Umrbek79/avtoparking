import json
import logging

from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

logger = logging.getLogger(__name__)


class ExitConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close()
            return

        parking = await self._get_parking(user)
        if not parking:
            await self.close()
            return

        self.group_name = f'exits_{parking.id}'
        try:
            await self.channel_layer.group_add(self.group_name, self.channel_name)
        except Exception:
            # Redis blip during connect — reject the socket instead of
            # letting the error surface as an unhandled ASGI exception.
            logger.warning('Channel layer unavailable, rejecting WebSocket connect', exc_info=True)
            await self.close()
            return
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def exit_event(self, event):
        await self.send(text_data=json.dumps(event['data']))

    @database_sync_to_async
    def _get_parking(self, user):
        from .views import get_parking_for_user, is_owner
        if not is_owner(user):
            return None
        return get_parking_for_user(user)
