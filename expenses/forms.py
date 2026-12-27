
from django import forms
from .models import Transaction, Category, UpcomingPayment

class CategorySelect(forms.Select):

    def create_option(
        self, name, value, label,
        selected, index, subindex=None, attrs=None
    ):

        option = super().create_option(
            name, value, label,
            selected, index, subindex, attrs
        )

        if hasattr(value, 'instance'):
            option['attrs']['data-type'] = (
                value.instance.category_type
            )

        return option
class TransactionForm(forms.ModelForm):

    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        widget=CategorySelect(),
        empty_label="Select a category"
    )

    class Meta:
        model = Transaction

        fields = (
            'type',
            'category',
            'merchant',
            'amount',
            'time',
        )

        widgets = {
            'merchant': forms.TextInput(
                attrs={
                    'placeholder': 'e.g. Spotify, Flipkart, Swiggy',
                    'autocomplete': 'off'
                }
            ),

            'time': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),

            'amount': forms.NumberInput(
                attrs={
                    'placeholder': '0.00',
                    'min': '0.01',
                    'step': '0.01'
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        transaction_type = cleaned_data.get('type')
        category = cleaned_data.get('category')

        if transaction_type and category:

            if category.category_type != transaction_type:

                self.add_error(
                    'category',
                    'Please select a category matching the transaction type.'
                )

        return cleaned_data
        
    def clean_amount(self):
        amount = self.cleaned_data['amount']

        if amount <= 0:
            raise forms.ValidationError(
                "Amount must be greater than zero."
            )

        return amount

    def clean_merchant(self):
        return self.cleaned_data['merchant'].strip()


class UpcomingPaymentForm(forms.ModelForm):

    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(
            category_type='expense'
        ).order_by('name'),
        widget=forms.Select(),
        empty_label="Select a category"
    )

    class Meta:
        model = UpcomingPayment

        fields = (
            'title',
            'merchant',
            'category',
            'amount',
            'due_date',
            'frequency',
        )

        widgets = {
            'title': forms.TextInput(
                attrs={
                    'placeholder': 'e.g. Spotify Premium'
                }
            ),

            'merchant': forms.TextInput(
                attrs={
                    'placeholder': 'e.g. Spotify, Netflix, Airtel',
                    'autocomplete': 'off'
                }
            ),

            'amount': forms.NumberInput(
                attrs={
                    'placeholder': '0.00',
                    'min': '0.01',
                    'step': '0.01'
                }
            ),

            'due_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),

            'frequency': forms.Select(),
        }

    def clean_amount(self):
        amount = self.cleaned_data['amount']

        if amount <= 0:
            raise forms.ValidationError(
                "Amount must be greater than zero."
            )

        return amount

    def clean_merchant(self):
        return self.cleaned_data['merchant'].strip()
    
