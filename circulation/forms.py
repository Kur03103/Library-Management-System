from django import forms
from django.contrib.auth.models import User
from catalog.models import BookCopy
from .models import BorrowTransaction
from django.db.models import Q

class IssueBookForm(forms.ModelForm):
    # Field to enter member username or select
    member_username = forms.CharField(max_length=150, help_text="Enter Member Username")
    copy_code = forms.CharField(max_length=20, help_text="Scan or Enter Copy Code")

    class Meta:
        model = BorrowTransaction
        fields = [] # We'll handle fields manually in clean

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('member_username')
        copy_code = cleaned_data.get('copy_code')

        try:
            member = User.objects.get(username=username)
            cleaned_data['member'] = member
        except User.DoesNotExist:
            raise forms.ValidationError(f"User '{username}' does not exist.")

        try:
            copy = BookCopy.objects.get(copy_code=copy_code)
            if copy.status != 'AVAILABLE':
                raise forms.ValidationError(f"Copy '{copy_code}' is currently {copy.status}.")
            cleaned_data['copy'] = copy
        except BookCopy.DoesNotExist:
            raise forms.ValidationError(f"Copy '{copy_code}' does not exist.")

        return cleaned_data

class ReturnBookForm(forms.Form):
    copy_code = forms.CharField(max_length=20, help_text="Scan or Enter Copy Code")
    
    def clean_copy_code(self):
        code = self.cleaned_data['copy_code']
        try:
            # Find active transaction
            # Active means status ISSUED or OVERDUE
            tx = BorrowTransaction.objects.filter(
                copy__copy_code=code, 
                status__in=['ISSUED', 'OVERDUE']
            ).first()
            
            if not tx:
                raise forms.ValidationError("No active borrow transaction found for this copy.")
            
            return tx
        except Exception as e:
            raise forms.ValidationError(f"Error: {str(e)}")
