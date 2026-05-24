"""
Представления чата.
Streaming ответы через SSE для HTMX.
"""
import json
import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import StreamingHttpResponse, JsonResponse
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from .models import Conversation, Message
from .services import AIService

logger = logging.getLogger('apps.chat')


@login_required
def chat_index(request, conversation_id=None):
    """Главная страница чата."""
    if conversation_id:
        conversation = get_object_or_404(
            Conversation, id=conversation_id, user=request.user
        )
    else:
        conversation = None

    conversations = Conversation.objects.filter(
        user=request.user, is_archived=False
    ).order_by('-updated_at')[:20]

    suggested_questions = [
        'Как уволить сотрудника по закону?',
        'Какие права у арендатора жилья?',
        'Как зарегистрировать ООО в Узбекистане?',
        'Какой срок исковой давности по долгам?',
    ]
    return render(request, 'chat/index.html', {
        'conversation': conversation,
        'conversations': conversations,
        'suggested_questions': suggested_questions,
    })


@login_required
def chat_history(request):
    """История всех диалогов."""
    query = request.GET.get('q', '')
    conversations = Conversation.objects.filter(user=request.user)

    if query:
        conversations = conversations.filter(title__icontains=query)

    conversations = conversations.order_by('-updated_at')

    return render(request, 'chat/history.html', {
        'conversations': conversations,
        'query': query,
    })


@login_required
@require_http_methods(['POST'])
def send_message(request, conversation_id=None):
    """
    Отправляет сообщение и возвращает streaming ответ AI.
    Используется через HTMX + SSE.
    """
    # Проверяем лимит вопросов
    if not request.user.has_questions_left():
        return JsonResponse({
            'error': str(_('Лимит вопросов исчерпан. Пожалуйста, обновите тариф.'))
        }, status=402)

    user_message = request.POST.get('message', '').strip()
    if not user_message:
        return JsonResponse({'error': 'Сообщение не может быть пустым'}, status=400)

    if len(user_message) > 5000:
        return JsonResponse({'error': 'Сообщение слишком длинное (макс. 5000 символов)'}, status=400)

    # Получаем или создаём диалог
    if conversation_id:
        conversation = get_object_or_404(
            Conversation, id=conversation_id, user=request.user
        )
    else:
        conversation = Conversation.objects.create(
            user=request.user,
            language=request.user.language,
            title=user_message[:100],
        )

    # Сохраняем сообщение пользователя
    Message.objects.create(
        conversation=conversation,
        role=Message.Role.USER,
        content=user_message,
    )
    request.user.decrement_questions()

    # Получаем историю диалога
    messages = conversation.get_messages()

    def stream_response():
        """Генератор для SSE streaming ответа."""
        full_response = []
        provider = 'claude'

        try:
            # Отправляем conversation_id для HTMX
            data = json.dumps({'type': 'conversation_id', 'id': str(conversation.id)})
            yield "data: " + data + "\n\n"

            for chunk in AIService.get_response(messages, conversation.language, stream=True):
                full_response.append(chunk)
                data = json.dumps({'type': 'chunk', 'content': chunk})
                yield "data: " + data + "\n\n"

        except Exception as e:
            logger.error(f"Ошибка AI: {e}")
            data = json.dumps({'type': 'error', 'message': 'Сервис временно недоступен'})
            yield "data: " + data + "\n\n"
            provider = 'error'
        finally:
            # Сохраняем полный ответ в БД
            if full_response:
                full_text = ''.join(full_response)
                Message.objects.create(
                    conversation=conversation,
                    role=Message.Role.ASSISTANT,
                    content=full_text,
                    ai_provider=provider,
                    model_used=provider,
                )
                conversation.messages_count = conversation.messages.count()
                conversation.updated_at = timezone.now()
                conversation.save(update_fields=['messages_count', 'updated_at'])

            data = json.dumps({'type': 'done'})
            yield "data: " + data + "\n\n"

    response = StreamingHttpResponse(
        stream_response(),
        content_type='text/event-stream',
    )
    response['Cache-Control'] = 'no-cache'
    response['X-Accel-Buffering'] = 'no'
    return response


@login_required
def new_conversation(request):
    """Создаёт новый диалог."""
    return redirect('chat')


@login_required
def delete_conversation(request, conversation_id):
    """Удаляет диалог."""
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    conversation.delete()
    return redirect('chat')
