
from django import forms
from .models import SupportRequest, SupportResponse

class SupportRequestForm(forms.ModelForm):

    class Meta:
        model = SupportRequest
        fields = [
            'title',
            'category',
            'description',
            'priority',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'عنوان درخواست را وارد کنید'
            }),

            'category': forms.Select(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'مشکل خود را به طور کامل توضیح دهید',
                'rows': 5
            }),

            'priority': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

        labels = {
            'title': 'عنوان درخواست',
            'category': 'دسته‌بندی درخواست',
            'description': 'شرح مشکل',
            'priority': 'اولویت درخواست',
        }

class SupportResponseForm(forms.ModelForm):
    class Meta:
        model = SupportResponse
        fields = ['message']

        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'پاسخ خود را برای کاربر بنویسید...',
                'rows': 5
            }),
        }

        labels = {
            'message': 'متن پاسخ کارشناس'
        }




        