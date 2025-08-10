from django.urls import path
from users.views import sign_up,sign_in,sign_out,activate_user,admin_dashboard,assign_role,create_group,group_list
from users.views import CustomLoginView,ProfileView,ChangePassword,CustomPasswordResetView,CustomPasswordResetConfirmView,EditProfileView,CustomLogoutView,CustomAssignView,CustomCreateGroupView,CustomGroupListView

from django.contrib.auth.views import LogoutView,PasswordChangeDoneView,PasswordChangeView
urlpatterns = [
    path('sign-up/',sign_up,name='sign-up'),
    # path('sign-in/',sign_in,name='sign-in'),
    path('sign-in/',CustomLoginView.as_view(),name='sign-in'),
    # path('sign-out/',sign_out,name='logout'),
    path('sign-out/',CustomLogoutView.as_view(),name='logout'),
    path('activate/<int:user_id>/<str:token>',activate_user),
    path('admin-dashboard/',admin_dashboard,name='admin-dashboard'),
    # path('assign-role/<int:user_id>/',assign_role,name='assign-role'),
    path('assign-role/<int:user_id>/',CustomAssignView.as_view(),name='assign-role'),
    # path('create-group/',create_group,name='create-group'),
    path('create-group/',CustomCreateGroupView.as_view(),name='create-group'),
    # path('group-list/',group_list,name='group-list'),
    path('group-list/',CustomGroupListView.as_view(),name='group-list'),
    path('profileview/',ProfileView.as_view(),name='profileview'),
    path('sign-out/',LogoutView.as_view(),name='logout'),
    path('password-change/',ChangePassword.as_view(),name='password-change'),
    path('password-done/',PasswordChangeDoneView.as_view(template_name='accounts/password_Changed_done.html'),name='password-change-done'),
    path('password-reset/',CustomPasswordResetView.as_view(),name='password-reset'),
    path('password-reset/confirm/<uidb64>/<token>',CustomPasswordResetConfirmView.as_view(),name='password_reset_confirm'),
    path('edit-profile/',EditProfileView.as_view(),name='edit-profile')
]
