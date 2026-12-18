from django.contrib.auth.forms import UserCreationForm
from .models import User
from django import forms

class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'role', 'phone', 'village', 'district', 'password1', 'password2')

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('photo', 'bio', 'phone', 'village', 'district')
        widgets = {'bio': forms.Textarea(attrs={'rows': 4})}