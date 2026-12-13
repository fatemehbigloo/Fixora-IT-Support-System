from django.db import models


class PendingRegistration(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField()
    password = models.CharField(max_length=128)
    verification_code = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    def __str__(self):
        return self.username

class PasswordReset(models.Model):
    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE
    )

    verification_code = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    attempts = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return f"Password reset: {self.user.username}"



class Profile(models.Model):

    ROLE_CHOICES = [
        ('user', 'کاربر عادی'),
        ('support', 'کارشناس پشتیبانی'),
        ('admin', 'مدیر سیستم'),
    ]

    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

class ContactMessage(models.Model):

    name = models.CharField(max_length=100, verbose_name='نام')
    email = models.EmailField(verbose_name='ایمیل')
    subject = models.CharField(max_length=200, verbose_name='موضوع')
    message = models.TextField(verbose_name='متن پیام')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ارسال')
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')

    def __str__(self):
        return self.subject

    class Meta:
        verbose_name = 'پیام تماس با ما'
        verbose_name_plural = 'پیام‌های تماس با ما'
        ordering = ['-created_at']


