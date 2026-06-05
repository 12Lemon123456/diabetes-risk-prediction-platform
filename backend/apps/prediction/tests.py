from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from django.urls import reverse
from unittest.mock import patch
import json
from .models import PredictionRecord, CoreFactor
from .forms import RiskPredictForm

User = get_user_model()


class PredictionFlowTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='test1234')
        from apps.accounts.models import Profile
        Profile.objects.get_or_create(user=self.user, defaults={'role': Profile.ROLE_PATIENT})

    def test_home_redirects_to_login_when_anonymous(self):
        """未登录访问首页应重定向到登录页"""
        r = self.client.get(reverse('prediction:home'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r.url)

    def test_home_page(self):
        """已登录用户访问首页应看到首页内容"""
        self.client.login(username='testuser', password='test1234')
        r = self.client.get(reverse('prediction:home'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('糖尿病预测', r.content.decode())

    def test_predict_requires_login(self):
        r = self.client.get(reverse('prediction:predict'))
        self.assertEqual(r.status_code, 302)

    @patch('apps.prediction.views.get_feature_columns')
    @patch('apps.prediction.views.predict')
    def test_predict_submit_with_mock_model(self, mock_predict, mock_cols):
        mock_cols.return_value = list(RiskPredictForm().fields.keys())
        mock_predict.return_value = (0.25, 'low')
        self.client.login(username='testuser', password='test1234')
        data = {f: 0.0 for f in RiskPredictForm().fields}
        data.update({'BMI': 24, 'CholCheck': 1, 'PhysActivity': 1, 'AnyHealthcare': 1, 'GenHlth': 3, 'Age': 5, 'Education': 4, 'Income': 5})
        r = self.client.post(reverse('prediction:predict'), data)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(PredictionRecord.objects.filter(user=self.user).count(), 1)
        rec = PredictionRecord.objects.get(user=self.user)
        self.assertEqual(rec.probability, 0.25)
        self.assertEqual(rec.risk_level, 'low')

    def test_core_factors_page(self):
        r = self.client.get(reverse('prediction:core_factors'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('核心因素', r.content.decode())

    def test_core_factors_with_data(self):
        CoreFactor.objects.create(name='BMI', weight=0.12, order=0)
        r = self.client.get(reverse('prediction:core_factors'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('BMI', r.content.decode())

    def test_history_requires_login(self):
        r = self.client.get(reverse('prediction:history'))
        self.assertEqual(r.status_code, 302)

    def test_history_logged_in(self):
        self.client.login(username='testuser', password='test1234')
        r = self.client.get(reverse('prediction:history'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('预测记录', r.content.decode())

    def test_statistics_redirects_patient(self):
        self.client.login(username='testuser', password='test1234')
        r = self.client.get(reverse('prediction:statistics'))
        self.assertEqual(r.status_code, 302)

    def test_statistics_allows_staff(self):
        staff = User.objects.create_user(username='staffuser', password='pass1234')
        from apps.accounts.models import Profile
        Profile.objects.update_or_create(user=staff, defaults={'role': Profile.ROLE_STAFF})
        self.client.login(username='staffuser', password='pass1234')
        r = self.client.get(reverse('prediction:statistics'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('统计', r.content.decode())

    def test_compare_requires_login(self):
        r = self.client.get(reverse('prediction:compare'))
        self.assertEqual(r.status_code, 302)

    def test_compare_logged_in(self):
        self.client.login(username='testuser', password='test1234')
        r = self.client.get(reverse('prediction:compare'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('个体', r.content.decode())

    def test_core_factors_export_pdf(self):
        r = self.client.get(reverse('prediction:core_factors_export_pdf'))
        if r.status_code == 503:
            self.assertIn('reportlab', r.content.decode())
        else:
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.get('Content-Type', ''), 'application/pdf')

    def test_chat_requires_login(self):
        r = self.client.get(reverse('prediction:chat'))
        self.assertEqual(r.status_code, 302)

    def test_chat_page_logged_in(self):
        self.client.login(username='testuser', password='test1234')
        r = self.client.get(reverse('prediction:chat'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('AI', r.content.decode())
        self.assertIn('讯飞星火', r.content.decode())

    @override_settings(XFYUN_SPARK_API_PASSWORD='')
    def test_chat_send_without_api_key_returns_demo_reply(self):
        """未配置 API 时返回演示模式回复，患者仍可使用对话"""
        self.client.login(username='testuser', password='test1234')
        r = self.client.post(
            reverse('prediction:chat_send'),
            data=json.dumps({'content': '你好'}),
            content_type='application/json',
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn('reply', data)
        self.assertIn('session_id', data)
        self.assertIn('演示模式', data.get('reply', ''))

    @override_settings(XFYUN_SPARK_API_PASSWORD='test-key')
    @patch('requests.Session')
    def test_chat_send_with_mock_xfyun_returns_reply(self, mock_session):
        mock_session.return_value.post.return_value.json.return_value = {
            'choices': [{'message': {'content': '我是讯飞助手'}}],
        }
        mock_session.return_value.post.return_value.raise_for_status = lambda: None
        self.client.login(username='testuser', password='test1234')
        r = self.client.post(
            reverse('prediction:chat_send'),
            data=json.dumps({'content': '你好'}),
            content_type='application/json',
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn('reply', data)
        self.assertEqual(data['reply'], '我是讯飞助手')
        self.assertTrue(mock_session.return_value.post.called)
        call_kwargs = mock_session.return_value.post.call_args[1]
        self.assertEqual(call_kwargs['json']['model'], 'spark-x')

    def test_feedback_requires_login(self):
        r = self.client.get(reverse('prediction:feedback_submit'))
        self.assertEqual(r.status_code, 302)

    def test_data_quality_redirects_patient(self):
        self.client.login(username='testuser', password='test1234')
        r = self.client.get(reverse('prediction:data_quality'))
        self.assertEqual(r.status_code, 302)
