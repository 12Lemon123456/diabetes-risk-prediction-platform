from django.urls import path
from . import views

app_name = 'prediction'
urlpatterns = [
    path('home/', views.home, name='home'),
    path('predict/', views.risk_predict, name='predict'),
    path('history/', views.my_history, name='history'),
    path('compare/', views.compare_individual_group, name='compare'),
    path('core-factors/', views.core_factors, name='core_factors'),
    path('core-factors/export-pdf/', views.core_factors_export_pdf, name='core_factors_export_pdf'),
    path('statistics/', views.statistics, name='statistics'),
    path('chat/', views.chat_page, name='chat'),
    path('chat/new-session/', views.chat_new_session, name='chat_new_session'),
    path('chat/history/', views.chat_history, name='chat_history'),
    path('chat/send/', views.chat_send, name='chat_send'),
    path('feedback/', views.feedback_submit, name='feedback_submit'),
    path('data-quality/', views.data_quality_report, name='data_quality'),
]
