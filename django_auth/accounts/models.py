from django.db import models
from django.db import models
from django.contrib.auth.models import User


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





class SupportRequest(models.Model):

    CATEGORY_CHOICES = [
        ('software', 'نرم‌افزار'),
        ('hardware', 'سخت‌افزار'),
        ('network', 'شبکه'),
        ('other', 'سایر'),
    ]

    PRIORITY_CHOICES = [
        ('normal', 'عادی'),
        ('medium', 'متوسط'),
        ('urgent', 'فوری'),
    ]

    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('in_progress', 'در حال انجام'),
        ('answered', 'پاسخ داده شده'),
        ('closed', 'بسته شده'),
    ]

    title = models.CharField(max_length=200, verbose_name='عنوان درخواست')

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        verbose_name='دسته‌بندی'
    )

    description = models.TextField(verbose_name='شرح مشکل')

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='normal',
        verbose_name='اولویت'
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='support_requests',
        verbose_name='ثبت‌کننده'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='وضعیت درخواست'
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'درخواست پشتیبانی'
        verbose_name_plural = 'درخواست‌های پشتیبانی'
        ordering = ['-created_at']



class SupportResponse(models.Model):

    SENDER_CHOICES = [
        ('user', 'کاربر'),
        ('support', 'کارشناس پشتیبانی'),
    ]

    support_request = models.ForeignKey(
        SupportRequest,
        on_delete=models.CASCADE,
        related_name='responses',
        verbose_name='درخواست پشتیبانی'
    )

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='support_messages',
        default=1,
        verbose_name='فرستنده پیام'
    )

    sender_type = models.CharField(
        max_length=10,
        choices=SENDER_CHOICES,
        default='support',
        verbose_name='نوع فرستنده'
    )

    message = models.TextField(
        verbose_name='متن پیام'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ارسال'
    )

    def __str__(self):
        return f"پیام {self.sender.username} برای {self.support_request.title}"

    class Meta:
        verbose_name = 'پیام پشتیبانی'
        verbose_name_plural = 'پیام‌های پشتیبانی'
        ordering = ['created_at']




    