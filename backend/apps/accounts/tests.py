from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Profile

User = get_user_model()


class RegisterTest(TestCase):
    def test_register_page_get(self):
        r = self.client.get(reverse('accounts:register'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('注册', r.content.decode())

    def test_register_page_has_password_toggle(self):
        """注册页应包含密码显示/隐藏功能"""
        r = self.client.get(reverse('accounts:register'))
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('显示密码', html)
        self.assertIn('隐藏密码', html)

    def test_register_patient_success(self):
        data = {
            'username': 'patient2',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
            'role': Profile.ROLE_PATIENT,
            'work_id': '',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 302)
        self.assertTrue(User.objects.filter(username='patient2').exists())
        profile = User.objects.get(username='patient2').profile
        self.assertEqual(profile.role, Profile.ROLE_PATIENT)
        self.assertEqual(profile.work_id, '')

    def test_register_doctor_without_work_id_fails(self):
        data = {
            'username': 'doctor1',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
            'role': Profile.ROLE_STAFF,
            'work_id': '',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='doctor1').exists())
        self.assertIn('工作编号', r.content.decode())

    def test_register_doctor_with_work_id_success(self):
        data = {
            'username': 'doctor1',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
            'role': Profile.ROLE_STAFF,
            'work_id': 'D001',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 302)
        profile = User.objects.get(username='doctor1').profile
        self.assertEqual(profile.role, Profile.ROLE_STAFF)
        self.assertEqual(profile.work_id, 'D001')

    def test_register_accepts_password_min_6_chars(self):
        """密码至少6位：6位符合要求的密码应注册成功"""
        data = {
            'username': 'user6',
            'password1': 'Abc12!',
            'password2': 'Abc12!',
            'role': Profile.ROLE_PATIENT,
            'work_id': '',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 302, msg=r.content.decode() if r.status_code != 302 else '')
        self.assertTrue(User.objects.filter(username='user6').exists())

    def test_register_accepts_6_digit_password(self):
        """仅保留至少6位：6位纯数字密码可注册"""
        data = {
            'username': 'user666',
            'password1': '123456',
            'password2': '123456',
            'role': Profile.ROLE_PATIENT,
            'work_id': '',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 302, msg=r.content.decode() if r.status_code != 302 else '')
        self.assertTrue(User.objects.filter(username='user666').exists())

    def test_register_rejects_password_under_6_chars(self):
        """密码至少6位：少于6位应注册失败"""
        data = {
            'username': 'user5',
            'password1': 'Abc1!',
            'password2': 'Abc1!',
            'role': Profile.ROLE_PATIENT,
            'work_id': '',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username='user5').exists())
        self.assertIn('至少 6 个字符', r.content.decode())

    def test_register_redirects_to_login_page(self):
        """注册成功后应跳转到登录页（不自动登录）"""
        data = {
            'username': 'newuser',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
            'role': Profile.ROLE_PATIENT,
            'work_id': '',
        }
        r = self.client.post(reverse('accounts:register'), data)
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r.url)
        self.assertIn('registered=1', r.url)
        # 未登录，session 中无用户
        self.assertFalse(self.client.session.get('_auth_user_id'))

    def test_login_shows_registered_message(self):
        """带 registered=1 访问登录页应显示注册成功提示"""
        r = self.client.get(reverse('accounts:login') + '?registered=1')
        self.assertEqual(r.status_code, 200)
        self.assertIn('注册成功，请登录', r.content.decode())


class LoginLogoutTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u1', password='pass1234')
        Profile.objects.get_or_create(user=self.user, defaults={'role': Profile.ROLE_PATIENT})

    def test_login_page_get(self):
        r = self.client.get(reverse('accounts:login'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('登录', r.content.decode())

    def test_login_page_has_password_toggle(self):
        """登录页应包含密码显示/隐藏功能"""
        r = self.client.get(reverse('accounts:login'))
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('显示密码', html)
        self.assertIn('隐藏密码', html)

    def test_login_success(self):
        r = self.client.post(reverse('accounts:login'), {'username': 'u1', 'password': 'pass1234'})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(self.client.session.get('_auth_user_id'))

    def test_logout_get_redirects_to_login(self):
        self.client.login(username='u1', password='pass1234')
        r = self.client.get(reverse('accounts:logout'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r.url)
        self.assertFalse(self.client.session.get('_auth_user_id'))


class ProfileEditTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u2', password='pass1234', first_name='张', last_name='三')
        Profile.objects.get_or_create(user=self.user, defaults={'role': Profile.ROLE_PATIENT, 'phone': '', 'id_number': ''})

    def test_profile_edit_requires_login(self):
        r = self.client.get(reverse('accounts:profile_edit'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('login', r.url)

    def test_profile_edit_get_shows_form(self):
        self.client.login(username='u2', password='pass1234')
        r = self.client.get(reverse('accounts:profile_edit'))
        self.assertEqual(r.status_code, 200)
        self.assertIn('个人资料', r.content.decode())

    def test_profile_edit_post_updates_and_redirects(self):
        self.client.login(username='u2', password='pass1234')
        r = self.client.post(reverse('accounts:profile_edit'), {
            'first_name': '三',
            'last_name': '张',
            'id_number': '110101199001011234',
            'phone': '13800138000',
        })
        self.assertEqual(r.status_code, 302)
        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.last_name, '张')
        self.assertEqual(self.user.first_name, '三')
        self.assertEqual(self.user.profile.id_number, '110101199001011234')
        self.assertEqual(self.user.profile.phone, '13800138000')
