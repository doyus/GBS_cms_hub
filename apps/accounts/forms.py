from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile, Department


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True, label='姓名')
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=False,
        label='所属部门'
    )
    position = forms.CharField(max_length=100, required=False, label='职位')
    phone = forms.CharField(max_length=20, required=False, label='手机号')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'department', 'position', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        if commit:
            user.save()
            profile = user.profile
            profile.department = self.cleaned_data['department']
            profile.position = self.cleaned_data['position']
            profile.phone = self.cleaned_data['phone']
            profile.role = 'editor'
            profile.save()
        return user


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=True, label='姓名')
    email = forms.EmailField(required=True, label='邮箱')
    avatar = forms.URLField(required=False, label='头像URL')

    class Meta:
        model = UserProfile
        fields = ['department', 'position', 'phone', 'avatar']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile.save()
        return profile
