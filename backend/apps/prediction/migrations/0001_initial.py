# Generated manually for diabetes_system

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='CoreFactor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=64, verbose_name='因素名')),
                ('weight', models.FloatField(verbose_name='权重')),
                ('order', models.PositiveSmallIntegerField(default=0, verbose_name='排序')),
            ],
            options={
                'verbose_name': '核心因素',
                'verbose_name_plural': '核心因素',
                'ordering': ['order'],
            },
        ),
        migrations.CreateModel(
            name='PredictionRecord',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('probability', models.FloatField(verbose_name='患病概率')),
                ('risk_level', models.CharField(choices=[('low', '低风险 (<30%)'), ('medium', '中风险 (30%-60%)'), ('high', '高风险 (>60%)')], max_length=10, verbose_name='风险等级')),
                ('features_json', models.JSONField(blank=True, default=dict, verbose_name='输入特征')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='predictions', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': '预测记录',
                'verbose_name_plural': '预测记录',
                'ordering': ['-created_at'],
            },
        ),
    ]
