from django.contrib.auth import authenticate, login,logout
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from users.forms import CustomRegistrationForm,LoginForm,AssignRoleForm,CreateGroupForm,CustomPasswordChangeForm,CustomPasswordResetForm,CustomPasswordResetConfirmForm,EditProfileForm
from django.contrib.auth.models import Group
from django.contrib.auth.tokens import default_token_generator
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required,user_passes_test
from django.db.models import Prefetch
from django.contrib.auth.views import LoginView,PasswordChangeView,PasswordResetView,PasswordResetConfirmView,LogoutView
from django.views.generic import TemplateView,UpdateView,View,FormView,CreateView,ListView
from django.urls import reverse_lazy
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
# Create your views here.
User=get_user_model()

def sign_up(request):
    form=CustomRegistrationForm()
    if request.method=='POST':
        form=CustomRegistrationForm(request.POST)
        if form.is_valid():
            user=form.save(commit=False)
            user.set_password(form.cleaned_data.get('password1'))
            user.is_active=False
            user.save()
            messages.success(request, 'A confirmation mail sent. please chack')
            return redirect('sign-in')
    else:
        print("form is not")
    return render(request,'registration/register.html',{'form':form})

def sign_in(request):
    form=LoginForm()
    if request.method == 'POST':
        form=LoginForm(data=request.POST)
        if form.is_valid():
            user=form.get_user()
            login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {
                'error': 'Invalid username or password'
            })
    return render(request, 'login.html',{'form':form})
#CBV for sign in
class CustomLoginView(LoginView):
    form_class=LoginForm
    def get_success_url(self):
        next_url=self.request.GET.get('next')
        return next_url if next_url else super().get_success_url()

def is_admin(user):
    return user.groups.filter(name='Admin').exists()

@login_required
def sign_out(request):
    if request.method == 'POST':
        logout(request)
        return redirect('sign-in')
    return HttpResponse('black')

#CBV for sign out
@method_decorator(login_required, name='dispatch')
class CustomLogoutView(LogoutView):
    next_page=('sign-in')

def activate_user(request, user_id, token):
    try:
        user = User.objects.get(id=user_id)
        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            return redirect('sign-in')
        else:
            return HttpResponse('Invalid Id or token')

    except User.DoesNotExist:
        return HttpResponse('User not found')

@user_passes_test(is_admin,login_url='no-permission')    
def admin_dashboard(request):
    users=User.objects.prefetch_related(
        Prefetch('groups',queryset=Group.objects.all(),to_attr='all_groups')
    ).all()
    for user in users:
        if user.all_groups:
            user.group_name=user.all_groups[0].name
        else:
            user.group_name='no group assigned'
    return render(request,'dashboard_admin.html',{'users':users})

@user_passes_test(is_admin,login_url='no-permission')
def assign_role(request,user_id):
    user=User.objects.get(id=user_id)
    form=AssignRoleForm()

    if request.method=='POST':
        form=AssignRoleForm(request.POST)
        if form.is_valid():
            role=form.cleaned_data.get('role')
            user.groups.clear()
            user.groups.add(role)
            messages.success(request,f'User {user.username} has been assigned to the {role.name}role')
            return redirect('admin-dashboard')
    return render(request,'assign_role.html',{'form':form})

#CBV for Assign 
assign = [login_required, user_passes_test(is_admin, login_url='no-permission')]
@method_decorator(assign, name='dispatch')
class CustomAssignView(FormView):
    template_name='assign_role.html'
    form_class=AssignRoleForm
    def dispatch(self, request, *args, **kwargs):
        self.user_obj=get_object_or_404(User,id=kwargs['user_id'])
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
            role=form.cleaned_data.get('role')
            self.user_obj.groups.clear()
            self.user_obj.groups.add(role)
            messages.success(self.request,f'User {self.user_obj.username} has been assigned to the {role.name}role')
            return redirect('admin-dashboard')

@user_passes_test(is_admin,login_url='no-permission')
def create_group(request):
    form=CreateGroupForm()
    if request.method=='POST':
        form=CreateGroupForm(request.POST)
        if form.is_valid():
            group=form.save()
            messages.success(request, f'Group {group.name} has bee create successfull')
            return redirect('create-group')
    
    return render(request,'create_group.html',{'form': form})

#CBV for group
group=[login_required,user_passes_test(is_admin,login_url='no-permission')]
@method_decorator(group,name='dispatch')
class CustomCreateGroupView(CreateView):
    template_name='create_group.html'
    form_class=CreateGroupForm()
    success_url=reverse_lazy('create-group')

    def form_valid(self, form):
        group=form.save()
        messages.success(self.request,f'Group {group.name} has been create successfull')    
        return super().form_valid(form)
    


@user_passes_test(is_admin,login_url='no-permission')
def group_list(request):

    groups = Group.objects.prefetch_related('permissions').all()
    return render(request, 'group_list.html', {'groups': groups})

#CBV for group list
grouplist=[user_passes_test(is_admin,login_url='no-permission')]
@method_decorator()
class CustomGroupListView(ListView):
    template_name='group_list.html'
    model=Group
    context_object_name='groups'
    def get_queryset(self):
        return Group.objects.prefetch_related('permissions').all() 
    

class ProfileView(TemplateView):
    template_name='accounts/profile.html'

    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        user=self.request.user
        context['username']=user.username
        context['email']=user.email
        context['name']=user.get_full_name()
        context['bio']=user.bio
        context['profile_image']=user.profile_image

        context['member_since']=user.date_joined
        context['last_login']=user.last_login
        return context
    
class ChangePassword(PasswordChangeView):
    template_name='accounts/password_change.html'
    form_class=CustomPasswordChangeForm


class CustomPasswordResetView(PasswordResetView):
        form_class = CustomPasswordResetForm
        template_name = 'registration/reset_password.html'
        success_url = reverse_lazy('sign-in')
        html_email_template_name='registration/reset_email.html'

        def get_context_data(self, **kwargs):
            context = super().get_context_data(**kwargs)
            context['protocol'] = 'https' if self.request.is_secure() else 'http'
            context['domain'] = self.request.get_host()
            return context

        def form_valid(self, form):
            messages.success(self.request, 'A Reset email sent. Please check your email')
            return super().form_valid(form)
        

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    form_class = CustomPasswordResetConfirmForm
    template_name = 'registration/reset_password.html'
    success_url = reverse_lazy('sign-in')

    def form_valid(self, form):
        messages.success(
        self.request, 'Password reset successfully')
        return super().form_valid(form)


"""class EditProfileView(UpdateView):
    model = User
    form_class = EditProfileForm
    template_name = 'accounts/update_profile.html'
    context_object_name = 'form'

    def get_object(self):
        return self.request.user

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['userprofile'] = UserProfile.objects.get(user=self.request.user)
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_profile = UserProfile.objects.get(user=self.request.user)
        print("views", user_profile)
        context['form'] = self.form_class(
            instance=self.object, userprofile=user_profile)
        return context

    def form_valid(self, form):
        form.save(commit=True)
        return redirect('profileview')
        """

class EditProfileView(UpdateView):
    model=User
    form_class=EditProfileForm
    template_name='accounts/update_profile.html'
    context_object_name='form'

    def get_object(self):
        return self.request.user
    
    def form_valid(self, form):
        form.save()
        return redirect('profileview')