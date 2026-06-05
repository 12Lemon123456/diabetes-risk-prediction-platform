from django.contrib import admin
from .models import PredictionRecord, CoreFactor, ChatMessage, Feedback

@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'probability', 'risk_level', 'created_at')
    list_filter = ('risk_level',)
    search_fields = ('user__username',)

@admin.register(CoreFactor)
class CoreFactorAdmin(admin.ModelAdmin):
    list_display = ('name', 'weight', 'order')

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'role', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'content')

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('user__username', 'comment')
