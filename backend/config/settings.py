import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent

# Load environment variables from portfolio root .env (do not commit .env)
_env_file = ROOT_DIR / '.env'
if _env_file.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_file)
    except ImportError:
        pass

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-secret-change-in-production')

DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'apps.accounts.apps.AccountsConfig',
    'apps.prediction',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [ROOT_DIR / 'frontend' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.accounts.context_processors.user_profile',
            ],
        },
    },
]
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# 仅保留「至少6位」；不校验常见密码、全数字、与个人信息相似等
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 6}},
]

LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static'] if (BASE_DIR / 'static').exists() else []
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 模型文件目录：将 Kaggle 下载的 diabetes_model.keras / scaler.joblib / feature_cols.joblib 放于此目录或 MODEL_ASSETS 指定路径
MODEL_ASSETS = os.environ.get('MODEL_ASSETS', str(ROOT_DIR / 'models'))
# 讯飞星火大模型 API（AI 对话）。鉴权信息在控制台获取：https://console.xfyun.cn/services/bmx1
# HTTP 鉴权：使用 APIPassword（格式 APIKey:APISecret），文档：https://www.xfyun.cn/doc/spark/X1http.html
XFYUN_SPARK_API_PASSWORD = os.environ.get('XFYUN_SPARK_API_PASSWORD', '')
# X1.5：v2/chat/completions；X2：x2/chat/completions，对应 model 均为 spark-x
XFYUN_SPARK_CHAT_URL = os.environ.get('XFYUN_SPARK_CHAT_URL', 'https://spark-api-open.xf-yun.com/v2/chat/completions')
XFYUN_SPARK_MODEL = os.environ.get('XFYUN_SPARK_MODEL', 'spark-x')
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = '/home/'
LOGOUT_REDIRECT_URL = '/accounts/login/'
