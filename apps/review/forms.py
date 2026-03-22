from django import forms


class ReviewForm(forms.Form):
    ACTION_CHOICES = [
        ('approve', '通过'),
        ('reject', '驳回'),
    ]
    
    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.RadioSelect,
        label='审核操作'
    )
    comment = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        label='审核意见',
        required=True
    )
