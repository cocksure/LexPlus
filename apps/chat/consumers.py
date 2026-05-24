"""
WebSocket потребитель для чата.
Streaming ответы через Django Channels.
"""
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

logger = logging.getLogger('apps.chat')


class ChatConsumer(AsyncWebsocketConsumer):
    """WebSocket консьюмер для чата в реальном времени."""

    async def connect(self):
        """Подключение к WebSocket."""
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.user = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        await self.accept()
        logger.info(f"WebSocket подключён: {self.user.email}")

    async def disconnect(self, close_code):
        """Отключение от WebSocket."""
        logger.info(f"WebSocket отключён: {close_code}")

    async def receive(self, text_data):
        """Получение сообщения от клиента."""
        data = json.loads(text_data)
        message = data.get('message', '')

        if not message:
            return

        # Проверяем лимит
        has_questions = await self._check_questions()
        if not has_questions:
            await self.send(json.dumps({
                'type': 'error',
                'message': 'Лимит вопросов исчерпан'
            }))
            return

        # Отправляем streaming ответ
        await self.stream_ai_response(message)

    async def stream_ai_response(self, message: str):
        """Стримит ответ AI клиенту."""
        from .services import AIService
        from .models import Conversation, Message

        try:
            conversation = await database_sync_to_async(
                Conversation.objects.get
            )(id=self.conversation_id, user=self.user)

            # Сохраняем сообщение пользователя
            await database_sync_to_async(Message.objects.create)(
                conversation=conversation,
                role='user',
                content=message,
            )

            messages = await database_sync_to_async(conversation.get_messages)()

            full_response = []
            for chunk in AIService.get_response(messages, conversation.language, stream=True):
                full_response.append(chunk)
                await self.send(json.dumps({'type': 'chunk', 'content': chunk}))

            # Сохраняем ответ
            if full_response:
                await database_sync_to_async(Message.objects.create)(
                    conversation=conversation,
                    role='assistant',
                    content=''.join(full_response),
                    ai_provider='claude',
                )

            await self.send(json.dumps({'type': 'done'}))

        except Exception as e:
            logger.error(f"WebSocket ошибка: {e}")
            await self.send(json.dumps({'type': 'error', 'message': str(e)}))

    @database_sync_to_async
    def _check_questions(self):
        return self.user.has_questions_left()
