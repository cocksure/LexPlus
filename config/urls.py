"""Главный маршрутизатор URL для LexPlus."""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.views.static import serve
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from apps.accounts import views as account_views

# API маршруты (без i18n prefix)
api_urlpatterns = [
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('accounts/', include('apps.accounts.api_urls')),
    path('billing/', include('apps.billing.api_urls')),
    path('chat/', include('apps.chat.api_urls')),
    path('documents/', include('apps.documents.api_urls')),
]

urlpatterns = [
    # Service Worker — должен быть доступен с корня сайта
    path('sw.js', serve, {'path': 'pwa/sw.js', 'document_root': settings.STATIC_ROOT or settings.BASE_DIR / 'static'}),
    # Смена языка
    path('i18n/', include('django.conf.urls.i18n')),
    # API
    path('api/v1/', include(api_urlpatterns)),

    # ── Наши views ПЕРВЫМИ — Django берёт первый совпавший pattern ──
    # Это гарантирует что наш красивый login показывается, а не allauth дефолт
    path('accounts/login/',    account_views.login_view,    name='login'),
    path('accounts/register/', account_views.register_view, name='register'),
    path('accounts/logout/',   account_views.logout_view,   name='logout'),
    path('accounts/profile/',  account_views.profile_view,  name='profile'),

    # ── Allauth ПОСЛЕ наших views — подхватывает Google OAuth и остальное ──
    path('accounts/', include('allauth.urls')),
]

# Маршруты с i18n (поддержка /ru/ и /uz/ prefix)
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('billing/', include('apps.billing.urls')),
    path('legal/', include('apps.legal.urls')),
    path('chat/', include('apps.chat.urls')),
    path('documents/', include('apps.documents.urls')),
    path('', include('apps.accounts.urls_home')),
    prefix_default_language=False,
)

# Медиа и статика в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    import debug_toolbar
    urlpatterns = [path('__debug__/', include(debug_toolbar.urls))] + urlpatterns
