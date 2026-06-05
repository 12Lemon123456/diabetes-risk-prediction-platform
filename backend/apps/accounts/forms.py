from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile


class ProfileEditForm(forms.Form):
    first_name = forms.CharField(max_length=30, required=False, label='姓名', widget=forms.TextInput(attrs={'class': 'form-input'}))
    last_name = forms.CharField(max_length=30, required=False, label='姓氏', widget=forms.TextInput(attrs={'class': 'form-input'}))
    id_number = forms.CharField(max_length=18, required=False, label='身份证号', widget=forms.TextInput(attrs={'class': 'form-input'}))
    phone = forms.CharField(max_length=20, required=False, label='手机号', widget=forms.TextInput(attrs={'class': 'form-input'}))
    gender = forms.ChoiceField(
        required=False,
        label='性别',
        choices=[('', '未填')] + list(Profile.GENDER_CHOICES),
        widget=forms.Select(attrs={'class': 'form-input'})
    )
    age = forms.IntegerField(required=False, label='年龄', min_value=1, max_value=150, widget=forms.NumberInput(attrs={'class': 'form-input', 'placeholder': '选填'}))

# 注册时仅开放「患者」与「医生」两种身份，医生对应后台的医护人员角色
REGISTER_ROLE_CHOICES = [
    (Profile.ROLE_PATIENT, '患者'),
    (Profile.ROLE_STAFF, '医生'),
]

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False, label='邮箱', widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': '选填'}))
    first_name = forms.CharField(max_length=30, required=False, label='姓名', widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '选填'}))
    role = forms.ChoiceField(
        choices=REGISTER_ROLE_CHOICES,
        initial=Profile.ROLE_PATIENT,
        label='身份',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    work_id = forms.CharField(
        label='工作编号',
        required=False,
        max_length=32,
        widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': '选择医生时必填'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'password1', 'password2', 'role', 'work_id')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''

    def clean(self):
        data = super().clean()
        if data.get('role') == Profile.ROLE_STAFF and not (data.get('work_id') or '').strip():
            self.add_error('work_id', '选择医生身份时请填写工作编号。')
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={
                    'role': self.cleaned_data['role'],
                    'work_id': (self.cleaned_data.get('work_id') or '').strip(),
                }
            )
        return user
