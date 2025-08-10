from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group,Permission
from django import forms
from task.forms import StyledFormMixin
import re
from django.contrib.auth.forms import AuthenticationForm,PasswordChangeForm,PasswordResetForm,SetPasswordForm

from users.models import CustomUser
from django.contrib.auth import get_user_model
# class RegisterForms(UserCreationForm):
#     class Meta:
#         model=User
#         fields=['username','first_name','last_name', 'password1','password2','email']
#     def __init__(self, *args, **kwargs):
#         super(UserCreationForm,self).__init__(*args, **kwargs)

#         for fieldname in ['username','password1','password2']:
#             self.fields[fieldname].help_text=None

User=get_user_model()
class CustomRegistrationForm(StyledFormMixin,forms.ModelForm):
    password1=forms.CharField(widget=forms.PasswordInput)
    confirm_password=forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model=User
        fields=['username','first_name','last_name', 'password1','confirm_password','email']

    def clean_email(self):
        email=self.cleaned_data.get("email")
        email_exists=User.objects.filter(email=email).exists()
        if email_exists:
            raise forms.ValidationError('Email already exists')
        return email
            
    def clean_password1(self):
        password1=self.cleaned_data.get("password1")
        error=[]
        
        if len(password1)<=8:
            error.append('password must be at least 8 charter long')
        
        if not re.search(r'[A-Z]',password1):
            error.append('password must include at uppercase')
        
        if error:
            raise forms.ValidationError(error)
        return password1
    
    def clean(self):
        cleaned_data=super().clean()
        password1=cleaned_data.get('password1')
        confirm_password1=cleaned_data.get('password1')

        if password1 and confirm_password1 and password1!= confirm_password1:
            raise forms.ValidationError('password do not match')
        
        return cleaned_data
    
class LoginForm(StyledFormMixin,AuthenticationForm):
    def __init__(self, *arg, **kwarg):
        super().__init__(*arg, **kwarg)


class AssignRoleForm(StyledFormMixin, forms.Form):
    role = forms.ModelChoiceField(
    queryset=Group.objects.all(),
    empty_label="Select a Role"
)
    

class CreateGroupForm(StyledFormMixin,forms.ModelForm):
    permissions=forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Assign Permission'
    )
    
    class Meta:
        model=Group
        fields=['name','permissions']


class CustomPasswordChangeForm(StyledFormMixin, PasswordChangeForm):
    pass
class CustomPasswordResetForm(StyledFormMixin, PasswordResetForm):
    pass

class CustomPasswordResetConfirmForm(StyledFormMixin, SetPasswordForm):
    pass


"""class EditProfileForm(StyledFormMixin,forms.ModelForm):
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name']
    
    bio=forms.CharField(required=False,widget=forms.Textarea,label='bio')
    profile_image=forms.ImageField(required=False,label='profile image')

    def __init__(self, *args, **kwargs):
        self.userprofile=kwargs.pop('userprofile',None)
        super().__init__(*args, **kwargs)

    
        if self.userprofile:
            self.fields['bio'].initial=self.userprofile.bio
            self.fields['profile_image'].initial = self.userprofile.profile_image
    
    def save(self, commit =True):
        user= super().save(commit=False)

        if self.userprofile:
            self.userprofile.bio=self.cleaned_data.get('bio')
            self.userprofile.profile_image=self.cleaned_data.get('profile_image')

            if commit:
                self.userprofile.save()

        if commit:
            user.save()
        return user"""

class EditProfileForm(StyledFormMixin,forms.ModelForm):
    class Meta:
        model=CustomUser
        fields=['email','first_name','last_name','bio','profile_image']