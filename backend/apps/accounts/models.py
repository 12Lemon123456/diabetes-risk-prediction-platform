from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_PATIENT = 'patient'
    ROLE_STAFF = 'staff'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_PATIENT, '患者'),
        (ROLE_STAFF, '医护人员'),
        (ROLE_ADMIN, '管理员'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_PATIENT)
    id_number = models.CharField('身份证号', max_length=18, blank=True)
    phone = models.CharField('手机号', max_length=20, blank=True)
    work_id = models.CharField('工作编号', max_length=32, blank=True)
    GENDER_MALE = 'M'
    GENDER_FEMALE = 'F'
    GENDER_OTHER = 'O'
    GENDER_CHOICES = [
        (GENDER_MALE, '男'),
        (GENDER_FEMALE, '女'),
        (GENDER_OTHER, '其他'),
    ]
    gender = models.CharField('性别', max_length=2, choices=GENDER_CHOICES, blank=True)
    age = models.PositiveSmallIntegerField('年龄', null=True, blank=True)

    class Meta:
        verbose_name = '用户档案'
        verbose_name_plural = '用户档案'

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_patient(self):
        return self.role == self.ROLE_PATIENT

    @property
    def is_staff_or_admin(self):
        return self.role in (self.ROLE_STAFF, self.ROLE_ADMIN)
