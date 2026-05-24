"""Представления для правовой базы."""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import LawCategory, LawDocument


@login_required
def law_list(request):
    """Список категорий законов."""
    categories = LawCategory.objects.filter(is_active=True).prefetch_related('documents')
    return render(request, 'legal/list.html', {'categories': categories})


@login_required
def law_detail(request, pk):
    """Детальная страница правового документа."""
    document = get_object_or_404(LawDocument, pk=pk, is_active=True)
    return render(request, 'legal/detail.html', {'document': document})
