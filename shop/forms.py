from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'image']




# shop/forms.py
from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Product Description'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Price'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control', 'onchange': 'previewImage(event)'}),
        }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for field in self.fields.values():
                field.widget.attrs['class'] = 'form-control'

        labels = {
            'name': 'Product Name',
            'description': 'Product Description',
            'price': 'Price',
            'image': 'Product Image',
        }
        help_texts = {
            'price': 'Enter the price in USD.',
            'image': 'Upload an image of the product (optional).',
        }
        error_messages = {
            'name': {
                'max_length': 'The product name is too long.',
                'required': 'Please enter a product name.',
            },
            'price': {
                'invalid': 'Enter a valid price.',
                'required': 'Please enter the price of the product.',
            },
        }
