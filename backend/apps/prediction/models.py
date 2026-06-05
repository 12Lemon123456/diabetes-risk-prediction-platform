from django.db import models
from django.conf import settings

class PredictionRecord(models.Model):
    RISK_LOW = 'low'
    RISK_MEDIUM = 'medium'
    RISK_HIGH = 'high'
    RISK_CHOICES = [
        (RISK_LOW, '低风险 (<30%)'),
        (RISK_MEDIUM, '中风险 (30%-60%)'),
        (RISK_HIGH, '高风险 (>60%)'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='predictions', null=True, blank=True)
    probability = models.FloatField('患病概率')
    risk_level = models.CharField('风险等级', max_length=10, choices=RISK_CHOICES)
    # 原始输入特征可存 JSON，便于历史曲线与统计
    features_json = models.JSONField('输入特征', default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = '预测记录'
        verbose_name_plural = '预测记录'

    def __str__(self):
        return f"{self.probability:.2%} ({self.risk_level}) @ {self.created_at}"


class CoreFactor(models.Model):
    """核心因素权重，用于「患病核心因素展示」子模块 Top10 柱状图。"""
    name = models.CharField('因素名', max_length=64)
    weight = models.FloatField('权重')
    order = models.PositiveSmallIntegerField('排序', default=0)

    class Meta:
        ordering = ['order']
        verbose_name = '核心因素'
        verbose_name_plural = '核心因素'

    def __str__(self):
        return f"{self.name}: {self.weight}"


class ChatSession(models.Model):
    """一次对话会话；每次「新对话」会创建新会话，旧会话作为历史保留。"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_sessions')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = '对话会话'
        verbose_name_plural = '对话会话'


class ChatMessage(models.Model):
    """AI 对话记录，用于历史展示与上下文。"""
    ROLE_USER = 'user'
    ROLE_ASSISTANT = 'assistant'
    ROLE_CHOICES = [(ROLE_USER, '用户'), (ROLE_ASSISTANT, '助手')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_messages')
    session = models.ForeignKey(
        ChatSession, on_delete=models.CASCADE, related_name='messages',
        null=True, blank=True,
        help_text='归属会话；为空表示迁移前或未分会话的旧数据',
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField('内容')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = '对话消息'
        verbose_name_plural = '对话消息'


class Feedback(models.Model):
    """用户满意度反馈。"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='feedbacks')
    rating = models.PositiveSmallIntegerField('评分', help_text='1-5 分')  # 1-5
    comment = models.TextField('意见', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = '用户反馈'
        verbose_name_plural = '用户反馈'
