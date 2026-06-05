# -*- coding: utf-8 -*-
"""向数据库填充示例数据：示例用户、预测记录、核心因素、AI 对话与反馈。"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


def _feature_set(high_bp=0, high_chol=0, bmi=24, smoker=0, phys_activity=1, gen_hlth=3, age=5, **kwargs):
    """返回符合 RiskPredictForm 的 features_json 默认结构，可覆盖部分键。"""
    base = {
        'HighBP': high_bp,
        'HighChol': high_chol,
        'CholCheck': 1,
        'BMI': bmi,
        'Smoker': smoker,
        'Stroke': 0,
        'HeartDiseaseorAttack': 0,
        'PhysActivity': phys_activity,
        'Fruits': 0,
        'Veggies': 0,
        'HvyAlcoholConsump': 0,
        'AnyHealthcare': 1,
        'NoDocbcCost': 0,
        'GenHlth': gen_hlth,
        'MentHlth': 0,
        'PhysHlth': 0,
        'DiffWalk': 0,
        'Sex': 0,
        'Age': age,
        'Education': 4,
        'Income': 5,
    }
    base.update(kwargs)
    return base


class Command(BaseCommand):
    help = '向数据库添加示例数据：示例用户、预测记录、核心因素、AI 对话与反馈（重复运行会追加预测/对话/反馈，用户与核心因素会更新）'

    def handle(self, *args, **options):
        from apps.accounts.models import Profile
        from apps.prediction.models import PredictionRecord, CoreFactor, ChatSession, ChatMessage, Feedback

        now = timezone.now()

        # 1) 核心因素（与 seed_core_factors 一致）
        core_defaults = [
            ('BMI', 0.12), ('HighBP', 0.11), ('GenHlth', 0.10), ('Age', 0.09),
            ('HighChol', 0.08), ('PhysHlth', 0.07), ('MentHlth', 0.06),
            ('PhysActivity', 0.05), ('Smoker', 0.04), ('HeartDiseaseorAttack', 0.03),
        ]
        for i, (name, weight) in enumerate(core_defaults):
            CoreFactor.objects.update_or_create(name=name, defaults={'weight': weight, 'order': i})
        self.stdout.write(self.style.SUCCESS('已更新核心因素 %d 条' % len(core_defaults)))

        # 2) 示例用户与档案
        examples = [
            ('zhangsan', '张三', Profile.ROLE_PATIENT, 'M', 35, '310101199001011234', '13800138001'),
            ('lisi', '李四', Profile.ROLE_PATIENT, 'F', 52, '310101197201015678', '13900139002'),
            ('wangwu', '王五', Profile.ROLE_PATIENT, 'M', 48, '', '13700137003'),
            ('demo_patient', '演示患者', Profile.ROLE_PATIENT, 'F', 45, '', '13600136004'),
        ]
        created_users = []
        for username, full_name, role, gender, age, id_number, phone in examples:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': '%s@example.com' % username, 'first_name': full_name}
            )
            user.set_password('demo1234')
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user, defaults={'role': role})
            profile.role = role
            profile.gender = gender
            profile.age = age
            profile.id_number = id_number or ''
            profile.phone = phone or ''
            profile.save()
            created_users.append(user)

        self.stdout.write(self.style.SUCCESS('已创建/更新示例用户 %d 个（密码均为 demo1234）' % len(created_users)))

        # 3) 预测记录：每用户最多 2 条，避免重复运行堆积
        low_features = _feature_set(high_bp=0, high_chol=0, bmi=22, phys_activity=1, gen_hlth=2)
        medium_features = _feature_set(high_bp=1, high_chol=0, bmi=26, phys_activity=0, gen_hlth=3)
        high_features = _feature_set(high_bp=1, high_chol=1, bmi=30, smoker=1, phys_activity=0, gen_hlth=4)

        presets = [
            (0.22, PredictionRecord.RISK_LOW, low_features),
            (0.45, PredictionRecord.RISK_MEDIUM, medium_features),
            (0.68, PredictionRecord.RISK_HIGH, high_features),
        ]
        count_pred = 0
        for user in created_users:
            existing = PredictionRecord.objects.filter(user=user).count()
            to_add = max(0, 2 - existing)
            for i in range(to_add):
                prob, risk, feats = presets[i % len(presets)]
                PredictionRecord.objects.create(
                    user=user,
                    probability=prob,
                    risk_level=risk,
                    features_json=feats,
                    created_at=now - timedelta(days=to_add + 5 - i)
                )
                count_pred += 1
        if count_pred:
            self.stdout.write(self.style.SUCCESS('已添加预测记录 %d 条' % count_pred))

        # 4) AI 对话示例：为前两个用户各添加一段对话（仅当其尚无对话时）
        chat_pairs = [
            ('zhangsan', [
                ('user', '糖尿病日常饮食需要注意什么？'),
                ('assistant', '您好。糖尿病饮食建议：1）控制总热量，少油少盐；2）主食适量，优先粗粮；3）多吃蔬菜，适量水果；4）定时定量，避免暴饮暴食。建议结合医嘱与血糖监测调整。'),
                ('user', '可以吃水果吗？'),
                ('assistant', '可以适量吃。建议选择低GI水果（如苹果、梨、柚子），在两餐之间、血糖较稳时吃，每次约一个拳头大小，并相应减少当餐主食。'),
            ]),
            ('lisi', [
                ('user', '体检发现血糖偏高，算糖尿病吗？'),
                ('assistant', '单次血糖偏高不能确诊糖尿病，需复查空腹血糖、餐后2小时血糖或糖化血红蛋白等。建议到内分泌科进一步检查，由医生判断是糖尿病前期还是糖尿病，并制定干预方案。'),
            ]),
        ]
        count_chat = 0
        for username, messages in chat_pairs:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                continue
            if ChatMessage.objects.filter(user=user).exists():
                continue
            sess = ChatSession.objects.create(user=user)
            for i, (role, content) in enumerate(messages):
                ChatMessage.objects.create(
                    user=user,
                    session=sess,
                    role=role,
                    content=content,
                    created_at=now - timedelta(hours=2, minutes=len(messages) - i)
                )
                count_chat += 1
        if count_chat:
            self.stdout.write(self.style.SUCCESS('已添加 AI 对话消息 %d 条' % count_chat))

        # 5) 反馈示例：每用户最多 1 条
        count_fb = 0
        for user in created_users[:3]:
            if Feedback.objects.filter(user=user).exists():
                continue
            Feedback.objects.create(
                user=user,
                rating=4,
                comment='系统好用，预测结果有参考价值。',
                created_at=now - timedelta(days=1)
            )
            count_fb += 1
        if count_fb:
            self.stdout.write(self.style.SUCCESS('已添加用户反馈 %d 条' % count_fb))

        self.stdout.write(self.style.SUCCESS('示例数据填充完成。可登录示例账号：zhangsan / lisi / wangwu / demo_patient，密码：demo1234'))
