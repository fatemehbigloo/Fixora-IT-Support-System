
import secrets
from datetime import timedelta

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.conf import settings

from .models import PendingRegistration

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')

    return render(request, 'accounts/login.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username or not email or not password1 or not password2:
            messages.error(request, 'لطفاً تمام فیلدها را پر کن.')

        elif password1 != password2:
            messages.error(request, 'رمزهای عبور یکسان نیستند.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'این نام کاربری قبلاً ثبت شده است.')

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'این ایمیل قبلاً ثبت شده است.')

        else:
            code = f"{secrets.randbelow(1000000):06d}"

            PendingRegistration.objects.filter(
                username=username
            ).delete()

            PendingRegistration.objects.filter(
                email__iexact=email
            ).delete()

            pending = PendingRegistration.objects.create(
                username=username,
                email=email,
                password=make_password(password1),
                verification_code=make_password(code)
            )

            try:
                send_mail(
                    'کد تأیید ثبت‌نام NOVA',
                    f'کد تأیید شما: {code}\nاین کد تا ۱۰ دقیقه معتبر است.',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False
                )

                request.session['pending_registration_id'] = pending.id

                messages.success(
                    request,
                    'کد تأیید به ایمیل شما ارسال شد.'
                )

                return redirect('verify_email')

            except Exception:
                pending.delete()
                messages.error(
                    request,
                    'ارسال ایمیل با مشکل مواجه شد. دوباره تلاش کن.'
                )

    return render(request, 'accounts/register.html')



def verify_email_view(request):
    pending_id = request.session.get('pending_registration_id')

    if not pending_id:
        messages.error(request, 'درخواست ثبت‌نام معتبری پیدا نشد.')
        return redirect('register')

    pending = PendingRegistration.objects.filter(id=pending_id).first()

    if not pending:
        request.session.pop('pending_registration_id', None)
        messages.error(request, 'درخواست ثبت‌نام پیدا نشد.')
        return redirect('register')

    # بررسی اعتبار ۱۰ دقیقه‌ای کد
    if timezone.now() - pending.created_at > timedelta(minutes=10):
        pending.delete()
        request.session.pop('pending_registration_id', None)
        messages.error(request, 'کد تأیید منقضی شده است.')
        return redirect('register')

    if request.method == 'POST':

        # بررسی حداکثر تعداد تلاش‌ها
        if pending.attempts >= 5:
            pending.delete()
            request.session.pop('pending_registration_id', None)
            messages.error(request, 'تعداد تلاش‌های مجاز تمام شده است. دوباره ثبت‌نام کن.')
            return redirect('register')

        code = request.POST.get('code', '').strip()

        if code.isdigit() and len(code) == 6:

            if check_password(code, pending.verification_code):

                user = User(
                    username=pending.username,
                    email=pending.email
                )

                user.password = pending.password
                user.save()

                pending.delete()
                request.session.pop('pending_registration_id', None)

                login(request, user)

                messages.success(request, 'ایمیل شما تأیید شد. خوش آمدید!')
                return redirect('home')

        # افزایش تعداد تلاش‌های ناموفق
        pending.attempts += 1
        pending.save(update_fields=['attempts'])

        if pending.attempts >= 5:
            pending.delete()
            request.session.pop('pending_registration_id', None)
            messages.error(request, '۵ بار کد اشتباه وارد کردی. دوباره ثبت‌نام کن.')
            return redirect('register')

        remaining = 5 - pending.attempts

        messages.error(
            request,
            f'کد تأیید اشتباه است. {remaining} فرصت دیگر داری.'
        )

    return render(request, 'accounts/verify_email.html')


def home_view(request):
    return render(request, 'accounts/home.html')

def index_view(request):
    return render(request, 'accounts/index.html')