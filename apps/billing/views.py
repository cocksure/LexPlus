"""Представления биллинга: тарифы, оплата, вебхуки."""
import json
import logging
import hashlib
import base64
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.conf import settings
from .models import Plan, Subscription, Payment

logger = logging.getLogger('payments')


@login_required
def plans_view(request):
    """Страница выбора тарифного плана."""
    plans = Plan.objects.filter(is_active=True).order_by('order')
    current_subscription = Subscription.objects.filter(
        user=request.user, is_active=True, expires_at__gte=timezone.now()
    ).first()

    return render(request, 'billing/plans.html', {
        'plans': plans,
        'current_subscription': current_subscription,
    })


@login_required
def checkout_view(request, plan_id):
    """Страница оплаты выбранного плана."""
    plan = get_object_or_404(Plan, id=plan_id, is_active=True)

    # Создаём запись о платеже
    payment = Payment.objects.create(
        user=request.user,
        plan=plan,
        amount=plan.price_uzs,
        status=Payment.Status.PENDING,
        provider=request.POST.get('provider', Payment.Provider.PAYME),
    )

    return render(request, 'billing/payment.html', {
        'plan': plan,
        'payment': payment,
        'payme_merchant_id': settings.PAYME_MERCHANT_ID,
        'click_service_id': settings.CLICK_SERVICE_ID,
    })


@csrf_exempt
@require_POST
def payme_webhook(request):
    """Обработчик вебхуков от Payme."""
    # Проверяем авторизацию (Basic Auth)
    auth = request.META.get('HTTP_AUTHORIZATION', '')
    if not _verify_payme_auth(auth):
        return JsonResponse({'error': {'code': -32504, 'message': 'Forbidden'}}, status=403)

    try:
        data = json.loads(request.body)
        method = data.get('method')
        params = data.get('params', {})

        logger.info(f"Payme webhook: {method}, params: {params}")

        if method == 'CheckPerformTransaction':
            return _payme_check_perform(params)
        elif method == 'CreateTransaction':
            return _payme_create_transaction(params)
        elif method == 'PerformTransaction':
            return _payme_perform_transaction(params)
        elif method == 'CancelTransaction':
            return _payme_cancel_transaction(params)
        elif method == 'CheckTransaction':
            return _payme_check_transaction(params)
        else:
            return JsonResponse({'error': {'code': -32601, 'message': 'Method not found'}})

    except Exception as e:
        logger.error(f"Payme webhook error: {e}")
        return JsonResponse({'error': {'code': -32400, 'message': str(e)}})


@csrf_exempt
@require_POST
def click_webhook(request):
    """Обработчик вебхуков от Click.uz."""
    try:
        data = request.POST
        action = int(data.get('action', 0))

        logger.info(f"Click webhook: action={action}")

        # Верификация подписи
        if not _verify_click_sign(data):
            return JsonResponse({'error': -1, 'error_note': 'SIGN CHECK FAILED!'})

        payment_id = data.get('merchant_trans_id')
        amount = Decimal(data.get('amount', 0))

        try:
            payment = Payment.objects.get(id=payment_id)
        except Payment.DoesNotExist:
            return JsonResponse({'error': -5, 'error_note': 'Payment not found'})

        if action == 0:  # Prepare
            return JsonResponse({'error': 0, 'error_note': 'Success', 'click_trans_id': data.get('click_trans_id')})
        elif action == 1:  # Complete
            payment.status = Payment.Status.COMPLETED
            payment.transaction_id = data.get('click_trans_id', '')
            payment.completed_at = timezone.now()
            payment.save()
            _activate_subscription(payment)
            return JsonResponse({'error': 0, 'error_note': 'Success'})

    except Exception as e:
        logger.error(f"Click webhook error: {e}")
        return JsonResponse({'error': -1, 'error_note': str(e)})


def _verify_payme_auth(auth_header: str) -> bool:
    """Проверяет Basic Auth от Payme."""
    try:
        encoded = auth_header.replace('Basic ', '')
        decoded = base64.b64decode(encoded).decode('utf-8')
        _, password = decoded.split(':', 1)
        return password == settings.PAYME_SECRET_KEY
    except Exception:
        return False


def _verify_click_sign(data) -> bool:
    """Проверяет подпись запроса от Click."""
    sign_string = "{}{}{}{}{}{}{}".format(
        data.get('click_trans_id', ''),
        data.get('service_id', ''),
        settings.CLICK_SECRET_KEY,
        data.get('merchant_trans_id', ''),
        data.get('amount', ''),
        data.get('action', ''),
        data.get('sign_time', ''),
    )
    expected = hashlib.md5(sign_string.encode()).hexdigest()
    return expected == data.get('sign_string', '')


def _activate_subscription(payment: Payment):
    """Активирует подписку после успешной оплаты."""
    from datetime import timedelta

    if not payment.plan:
        return

    # Деактивируем старую подписку
    Subscription.objects.filter(
        user=payment.user, is_active=True
    ).update(is_active=False)

    # Создаём новую
    subscription = Subscription.objects.create(
        user=payment.user,
        plan=payment.plan,
        started_at=timezone.now(),
        expires_at=timezone.now() + timedelta(days=30),
        is_active=True,
    )

    # Обновляем тип подписки и лимит вопросов у пользователя
    payment.user.subscription_type = payment.plan.plan_type
    payment.user.questions_left = payment.plan.questions_per_month
    payment.user.questions_reset_date = timezone.now().date()
    payment.user.save(update_fields=['subscription_type', 'questions_left', 'questions_reset_date'])

    logger.info(f"Подписка активирована: {payment.user.email} — {payment.plan.name_ru}")
    return subscription


def _payme_check_perform(params):
    return JsonResponse({'result': {'allow': True}})


def _payme_create_transaction(params):
    return JsonResponse({'result': {'create_time': int(timezone.now().timestamp() * 1000), 'transaction': params.get('id'), 'state': 1}})


def _payme_perform_transaction(params):
    return JsonResponse({'result': {'perform_time': int(timezone.now().timestamp() * 1000), 'transaction': params.get('id'), 'state': 2}})


def _payme_cancel_transaction(params):
    return JsonResponse({'result': {'cancel_time': int(timezone.now().timestamp() * 1000), 'transaction': params.get('id'), 'state': -1}})


def _payme_check_transaction(params):
    return JsonResponse({'result': {'create_time': 0, 'perform_time': 0, 'cancel_time': 0, 'transaction': params.get('id'), 'state': 2, 'reason': None}})
