from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from django.conf.urls.i18n import i18n_patterns


urlpatterns = [
    path('admin/', admin.site.urls),
    
    path("api-auth/", include("rest_framework.urls")),
    path("i18n/", include("django.conf.urls.i18n")),
]
urlpatterns += i18n_patterns(
    path('', lambda request: redirect('transactions:new'), name='home'),
    path('accounts/', include('apps.accounts.urls')),
    path('', include('apps.dashboard.urls')),
    path('home/', lambda request: redirect('/'), name='home'), 
    path('bank/', include('apps.bank.urls')),
    path('transactions/', include('apps.transactions.urls')),
)
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    
    
    https://github.com/negin2314/Django_Bank_Transfer_application.git
    git checkout -b feature/add-i18n
    git branch
    git restore db.sqlite3