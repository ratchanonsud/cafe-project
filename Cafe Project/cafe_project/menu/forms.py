from django import forms
from .models import Order

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'address', 'payment_method']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ชื่อผู้รับ'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'เบอร์โทร'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'ที่อยู่จัดส่ง / ที่อยู่ติดต่อ',
                'rows': 4
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-select'
            }),
        }