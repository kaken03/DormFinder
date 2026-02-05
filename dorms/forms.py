from django import forms
from django.contrib.auth import authenticate
from django.forms import formset_factory
from .models import CustomUser, Dorm, DormImage

class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Password')
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Confirm Password')
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'role')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09XXXXXXXXX', 'maxlength': '11'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm:
            if password != password_confirm:
                raise forms.ValidationError("Passwords do not match.")
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(max_length=254, label='Email', widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Password')
    
    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')
        
        if email and password:
            try:
                user = CustomUser.objects.get(email=email)
                self.user = authenticate(username=user.username, password=password)
                if self.user is None:
                    raise forms.ValidationError("Invalid email or password.")
            except CustomUser.DoesNotExist:
                raise forms.ValidationError("Invalid email or password.")
        return cleaned_data
    
    def get_user(self):
        return getattr(self, 'user', None)


class DormForm(forms.ModelForm):
    class Meta:
        model = Dorm
        fields = ('name', 'description', 'price', 'location', 'availability')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dorm Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Dorm Description'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price per Month'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Location'}),
            'availability': forms.Select(attrs={'class': 'form-control'}),
        }


class DormImageForm(forms.Form):
    image = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}))


# Formset for multiple image uploads (max 3 images)
DormImageFormSet = formset_factory(DormImageForm, extra=3, max_num=3)


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'phone_number')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09XXXXXXXXX', 'maxlength': '11'}),
        }


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(max_length=254, label='Email', widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'}))
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            try:
                CustomUser.objects.get(email=email)
            except CustomUser.DoesNotExist:
                raise forms.ValidationError("No account found with this email address.")
        return email


class DormSearchForm(forms.Form):
    location = forms.CharField(max_length=255, required=False, label='Search by Location', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter location'}))
    min_price = forms.DecimalField(required=False, label='Min Price', widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Min'}))
    max_price = forms.DecimalField(required=False, label='Max Price', widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Max'}))
    availability = forms.ChoiceField(choices=[('', 'All'), ('available', 'Available'), ('full', 'Full')], required=False, widget=forms.Select(attrs={'class': 'form-control'}))
