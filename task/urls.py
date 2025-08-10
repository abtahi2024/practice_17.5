from django.urls import path
from task.views import manager_dashboard, user_dashboard, view_task, update_task, delete_task,task_details,create_task,dashboard,GreetingView,CreateTask,ViewProject,TaskDetails,ManagerDashboard,EmployeeDashboard,DeleteTask
urlpatterns = [
    # path('manager-dashboard/', manager_dashboard, name="manager-dashboard"),
    # path('user-dashboard/', user_dashboard,name='user-dashboard'),
    # path('create-task/', create_task, name='create-task'),
    # path('view_task/', view_task,name='view-task'),
    # path('<int:task_id>/task-details',task_details,name='task-details'),
    path('update-task/<int:id>/', update_task, name='update-task'),
    # path('delete-task/<int:id>/', delete_task, name='delete-task'),
    path('dashboard/',dashboard,name='dashboard'),
    path('greeting/',GreetingView.as_view(),name='greeting'),
    path('create-task/', CreateTask.as_view(), name='create-task'),
    path('view_task/',ViewProject.as_view(),name='view-task'),
    path('<int:task_id>/task-details',TaskDetails.as_view(),name='task-details'),
    path('manager-dashboard/',ManagerDashboard.as_view(),name='manager-dashboard'),
    path('user-dashboard/',EmployeeDashboard.as_view(),name='user-dashboard'),
    path('delete-task/<int:id>/', DeleteTask.as_view(), name='delete-task'),
]