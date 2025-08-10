from django.contrib import admin
from task.models import Task ,TaskDetail,Project,Employee
# Register your models here.

admin.site.register(Task)
admin.site.register(Employee)
admin.site.register(TaskDetail)
admin.site.register(Project)