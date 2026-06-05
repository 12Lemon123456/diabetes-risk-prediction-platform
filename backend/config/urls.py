from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/accounts/login/', permanent=False)),
    path('', include('apps.prediction.urls')),  # prediction 含 /home/, /predict/ 等
    path('accounts/', include('apps.accounts.urls')),
]
