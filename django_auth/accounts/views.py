
import secrets
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from .models import PendingRegistration, PasswordReset, Profile, SupportRequest, SupportResponse
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.conf import settings

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.views.decorators.http import require_POST
from .forms import SupportRequestForm, SupportResponseForm
from django.contrib.auth.decorators import login_required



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

            profile = getattr(user, 'profile', None)

            if profile:
                if profile.role == 'user':
                    return redirect('user_dashboard')

                elif profile.role == 'support':
                    return redirect('support_dashboard')

                elif profile.role == 'admin':
                    return redirect('admin_dashboard')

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
                    'Fixora | کد تأیید ثبت‌نام',

                    f'''سلام،

                از اینکه Fixora را برای مدیریت درخواست‌های پشتیبانی انتخاب کرده‌اید، سپاسگزاریم.

                برای تکمیل ثبت‌نام و تأیید آدرس ایمیل خود، کد زیر را وارد کنید:

                {code}

                این کد تا ۱۰ دقیقه معتبر است.

                اگر شما درخواست ثبت‌نام نداده‌اید، این ایمیل را نادیده بگیرید و کد را در اختیار دیگران قرار ندهید.

                با احترام،
                تیم پشتیبانی Fixora''',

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


def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()

        if not email:
            messages.error(request, 'لطفاً ایمیل خود را وارد کن.')
            return render(request, 'accounts/forgot_password.html')

        user = User.objects.filter(email__iexact=email).first()

        if user:
            code = f"{secrets.randbelow(1000000):06d}"

            PasswordReset.objects.filter(user=user).delete()

            reset = PasswordReset.objects.create(
                user=user,
                verification_code=make_password(code)
            )

            try:

                send_mail(
                    'Fixora | کد تأیید بازیابی رمز عبور',

                    f'''سلام،

                درخواست بازیابی رمز عبور حساب کاربری شما در Fixora ثبت شده است.

                کد تأیید شما:

                {code}

                این کد تا ۱۰ دقیقه معتبر است.

                اگر شما درخواست بازیابی رمز عبور نداده‌اید، این ایمیل را نادیده بگیرید و کد را در اختیار دیگران قرار ندهید.

                با احترام،
                تیم پشتیبانی Fixora''',

                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False
                )


                request.session['password_reset_user_id'] = user.id
                request.session.pop('password_reset_verified', None)

                return redirect('verify_password_reset')

            except Exception:
                reset.delete()

        messages.success(
            request,
            'اگر حسابی با این ایمیل وجود داشته باشد، کد بازیابی برای آن ارسال می‌شود.'
        )

    return render(request, 'accounts/forgot_password.html')

def verify_password_reset_view(request):
    user_id = request.session.get('password_reset_user_id')

    if not user_id:
        messages.error(request, 'درخواست بازیابی معتبری پیدا نشد.')
        return redirect('forgot_password')

    reset = PasswordReset.objects.filter(user_id=user_id).first()

    if not reset:
        request.session.pop('password_reset_user_id', None)
        messages.error(request, 'درخواست بازیابی پیدا نشد.')
        return redirect('forgot_password')

    # بررسی اعتبار ۱۰ دقیقه‌ای کد
    if timezone.now() - reset.created_at > timedelta(minutes=10):
        reset.delete()
        request.session.pop('password_reset_user_id', None)
        messages.error(request, 'کد بازیابی منقضی شده است.')
        return redirect('forgot_password')

    if request.method == 'POST':

        if reset.attempts >= 5:
            reset.delete()
            request.session.pop('password_reset_user_id', None)
            messages.error(request, 'تعداد تلاش‌های مجاز تمام شده است.')
            return redirect('forgot_password')

        code = request.POST.get('code', '').strip()

        if code.isdigit() and len(code) == 6:
            if check_password(code, reset.verification_code):

                request.session['password_reset_verified'] = True

                return redirect('reset_password')

        reset.attempts += 1
        reset.save(update_fields=['attempts'])

        if reset.attempts >= 5:
            reset.delete()
            request.session.pop('password_reset_user_id', None)
            messages.error(request, '۵ بار کد اشتباه وارد کردی. دوباره درخواست بده.')
            return redirect('forgot_password')

        remaining = 5 - reset.attempts

        messages.error(
            request,
            f'کد بازیابی اشتباه است. {remaining} فرصت دیگر داری.'
        )

    return render(request, 'accounts/verify_password_reset.html')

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
                Profile.objects.create(user=user, role='user')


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


def reset_password_view(request):

    user_id = request.session.get('password_reset_user_id')
    verified = request.session.get('password_reset_verified')

    if not user_id or not verified:
        messages.error(request, 'ابتدا باید کد بازیابی را تأیید کنی.')
        return redirect('forgot_password')

    reset = PasswordReset.objects.filter(user_id=user_id).first()

    if not reset:
        request.session.pop('password_reset_user_id', None)
        request.session.pop('password_reset_verified', None)
        messages.error(request, 'درخواست بازیابی پیدا نشد.')
        return redirect('forgot_password')

    if timezone.now() - reset.created_at > timedelta(minutes=10):
        reset.delete()
        request.session.pop('password_reset_user_id', None)
        request.session.pop('password_reset_verified', None)
        messages.error(request, 'مهلت بازیابی رمز عبور تمام شده است.')
        return redirect('forgot_password')

    if request.method == 'POST':
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not password1 or not password2:
            messages.error(request, 'هر دو فیلد رمز عبور را پر کن.')

        elif password1 != password2:
            messages.error(request, 'رمزهای عبور یکسان نیستند.')

        else:
            try:
                validate_password(password1, user=reset.user)

                user = reset.user
                user.set_password(password1)
                user.save()

                reset.delete()

                request.session.pop('password_reset_user_id', None)
                request.session.pop('password_reset_verified', None)

                messages.success(
                    request,
                    'رمز عبور با موفقیت تغییر کرد. اکنون وارد حساب شو.'
                )

                return redirect('login')

            except ValidationError as error:
                for message in error.messages:
                    messages.error(request, message)

    return render(request, 'accounts/reset_password.html')


@login_required
def user_dashboard_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'user':
        messages.error(request, 'شما به این پنل دسترسی ندارید.')
        return redirect('home')

    return render(request, 'accounts/user_dashboard.html')




@login_required
def support_dashboard_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'support':
        messages.error(request, 'شما به این پنل دسترسی ندارید.')
        return redirect('home')

    requests = SupportRequest.objects.all().prefetch_related(
        'responses',
        'responses__sender'
    ).order_by('-created_at')

    # درخواست‌های بررسی‌نشده
    pending_requests = requests.filter(status='pending')

    urgent_requests = pending_requests.filter(priority='urgent')
    medium_requests = pending_requests.filter(priority='medium')
    normal_requests = pending_requests.filter(priority='normal')

    # درخواست‌های پاسخ‌داده‌شده و باز
    answered_requests = requests.filter(status='answered')

    # درخواست‌های بسته‌شده
    closed_requests = requests.filter(status='closed')

    return render(request, 'accounts/support_dashboard.html', {
        'urgent_requests': urgent_requests,
        'medium_requests': medium_requests,
        'normal_requests': normal_requests,
        'answered_requests': answered_requests,
        'closed_requests': closed_requests,
        'pending_count': pending_requests.count(),
    })






@login_required
def respond_to_request(request, request_id):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'support':
        messages.error(request, 'شما به این بخش دسترسی ندارید.')
        return redirect('home')

    support_request = get_object_or_404(
        SupportRequest,
        id=request_id
    )

    if support_request.status == 'closed':
        messages.error(request, 'این درخواست بسته شده است.')
        return redirect('support_dashboard')

    if request.method == 'POST':
        form = SupportResponseForm(request.POST)

        if form.is_valid():
            response = form.save(commit=False)

            response.support_request = support_request
            response.sender = request.user
            response.sender_type = 'support'

            response.save()

            support_request.status = 'answered'
            support_request.save(update_fields=['status'])

            messages.success(request, 'پاسخ با موفقیت ثبت شد.')
            return redirect('support_dashboard')

    else:
        form = SupportResponseForm()

    return render(request, 'accounts/respond_to_request.html', {
        'form': form,
        'support_request': support_request
    })



@login_required
def admin_dashboard_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'admin':
        messages.error(request, 'شما به این پنل دسترسی ندارید.')
        return redirect('home')

    return render(request, 'accounts/admin_dashboard.html')


@login_required
def manage_users_view(request):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'admin':
        messages.error(request, 'شما به این بخش دسترسی ندارید.')
        return redirect('home')

    regular_users = Profile.objects.filter(
        role='user'
    ).select_related('user')

    support_experts = Profile.objects.filter(
        role='support'
    ).select_related('user')

    return render(request, 'accounts/manage_users.html', {
        'regular_users': regular_users,
        'support_experts': support_experts,
    })

@login_required
def add_user_view(request):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'admin':
        messages.error(request, 'شما به این بخش دسترسی ندارید.')
        return redirect('home')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        role = request.POST.get('role', '')

        if not username or not email or not password or not role:
            messages.error(request, 'لطفاً تمام فیلدها را تکمیل کنید.')
            return redirect('add_user')

        if role not in ['user', 'support']:
            messages.error(request, 'نقش انتخاب‌شده معتبر نیست.')
            return redirect('add_user')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'این نام کاربری قبلاً ثبت شده است.')
            return redirect('add_user')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'این ایمیل قبلاً ثبت شده است.')
            return redirect('add_user')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Profile.objects.create(
            user=user,
            role=role
        )

        messages.success(request, 'حساب کاربری با موفقیت ایجاد شد.')
        return redirect('manage_users')

    return render(request, 'accounts/add_user.html')

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')

@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'با موفقیت از حساب خود خارج شدید.')
    return redirect('index')


def contact_view(request):
    return render(request, 'accounts/contact.html')




@login_required
def create_support_request(request):

    if request.method == 'POST':
        form = SupportRequestForm(request.POST)

        if form.is_valid():
            support_request = form.save(commit=False)

            support_request.created_by = request.user

            support_request.save()

            messages.success(request, 'درخواست پشتیبانی با موفقیت ثبت شد.')

            return redirect('my_requests')

    else:
        form = SupportRequestForm()

    return render(request, 'accounts/create_support_request.html', {
        'form': form
    })



@login_required
def my_requests_view(request):

    requests = SupportRequest.objects.filter(
        created_by=request.user
    ).prefetch_related('responses').order_by('-created_at')

    return render(request, 'accounts/my_requests.html', {
        'requests': requests
    })


@login_required
def send_request_message(request, request_id):

    if request.method == 'POST':

        support_request = get_object_or_404(
            SupportRequest,
            id=request_id,
            created_by=request.user
        )

        if support_request.status == 'closed':
            messages.error(request, 'این درخواست بسته شده و امکان ارسال پیام وجود ندارد.')
            return redirect('my_requests')

        message_text = request.POST.get('message', '').strip()

        if not message_text:
            messages.error(request, 'متن پیام نمی‌تواند خالی باشد.')
            return redirect('my_requests')

        SupportResponse.objects.create(
            support_request=support_request,
            sender=request.user,
            sender_type='user',
            message=message_text
        )

        support_request.status = 'pending'
        support_request.save(update_fields=['status'])

        messages.success(request, 'پیام شما با موفقیت ارسال شد.')

    return redirect('my_requests')


@login_required
def close_support_request(request, request_id):

    if request.method != 'POST':
        return redirect('my_requests')

    support_request = get_object_or_404(
        SupportRequest,
        id=request_id,
        created_by=request.user
    )

    if support_request.status == 'closed':
        messages.info(request, 'این درخواست قبلاً بسته شده است.')
        return redirect('my_requests')

    support_request.status = 'closed'
    support_request.save(update_fields=['status'])

    messages.success(request, 'درخواست شما با موفقیت بسته شد.')

    return redirect('my_requests')

@login_required
@require_POST
def toggle_user_status(request, profile_id):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'admin':
        messages.error(request, 'شما اجازه انجام این عملیات را ندارید.')
        return redirect('home')

    target_profile = get_object_or_404(
        Profile,
        id=profile_id,
        role__in=['user', 'support']
    )

    if target_profile.user == request.user:
        messages.error(request, 'امکان غیرفعال کردن حساب خودتان وجود ندارد.')
        return redirect('manage_users')

    target_profile.user.is_active = not target_profile.user.is_active
    target_profile.user.save()

    if target_profile.user.is_active:
        messages.success(request, 'حساب کاربر با موفقیت فعال شد.')
    else:
        messages.success(request, 'حساب کاربر با موفقیت غیرفعال شد.')

    return redirect('manage_users')


@login_required
@require_POST
def change_user_role(request, profile_id):

    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'admin':
        messages.error(request, 'شما اجازه انجام این عملیات را ندارید.')
        return redirect('home')

    target_profile = get_object_or_404(
        Profile,
        id=profile_id,
        role__in=['user', 'support']
    )

    new_role = request.POST.get('role')

    if new_role not in ['user', 'support']:
        messages.error(request, 'نقش انتخاب‌شده معتبر نیست.')
        return redirect('manage_users')

    if target_profile.role == new_role:
        messages.info(request, 'این کاربر در حال حاضر همین نقش را دارد.')
        return redirect('manage_users')

    target_profile.role = new_role
    target_profile.save()

    messages.success(request, 'نقش کاربر با موفقیت تغییر کرد.')

    return redirect('manage_users')


@login_required
def reports_view(request):
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'admin':
        messages.error(request, 'شما به این بخش دسترسی ندارید.')
        return redirect('home')

    context = {
        'total_users': Profile.objects.filter(role='user').count(),
        'total_experts': Profile.objects.filter(role='support').count(),
        'total_requests': SupportRequest.objects.count(),
        'pending_requests': SupportRequest.objects.filter(status='pending').count(),
        'in_progress_requests': SupportRequest.objects.filter(status='in_progress').count(),
        'answered_requests': SupportRequest.objects.filter(status='answered').count(),
        'closed_requests': SupportRequest.objects.filter(status='closed').count(),
    }

    return render(request, 'accounts/reports.html', context)