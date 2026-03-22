from django import forms
from apps.accounts.models import UserProfile, Department
from apps.content.models import Category


class UserEditForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=True, label='姓名')
    email = forms.EmailField(required=True, label='邮箱')
    
    class Meta:
        model = UserProfile
        fields = ['first_name', 'email', 'department', 'position', 'phone', 'role', 'is_active']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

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


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description', 'parent']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user and user.profile.is_dept_admin() and not user.profile.is_super_admin():
            if user.profile.department:
                self.fields['parent'].queryset = Department.objects.filter(
                    id=user.profile.department.id
                )
        else:
            self.fields['parent'].queryset = Department.objects.all()
        
        self.fields['parent'].required = False

    def clean_parent(self):
        parent = self.cleaned_data.get('parent')
        if self.instance and parent:
            if parent.id == self.instance.id:
                raise forms.ValidationError('不能选择自己作为上级部门')
        return parent


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'parent', 'visibility', 'allowed_departments']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'visibility': forms.Select(attrs={'class': 'form-select'}),
            'allowed_departments': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['parent'].queryset = Category.objects.all()
        self.fields['parent'].required = False
        self.fields['allowed_departments'].queryset = Department.objects.all()
        self.fields['allowed_departments'].required = False

    def clean_slug(self):
        slug = self.cleaned_data.get('slug')
        if slug:
            queryset = Category.objects.filter(slug=slug)
            if self.instance:
                queryset = queryset.exclude(pk=self.instance.pk)
            if queryset.exists():
                raise forms.ValidationError('该URL标识已被使用')
        return slug
