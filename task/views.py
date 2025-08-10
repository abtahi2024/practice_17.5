from django.shortcuts import render
from django.shortcuts import get_list_or_404
# Create your views here.
from django.shortcuts import render, redirect
from django.http import HttpResponse
from task.forms import TaskForm, TaskModelForm, TaskDetailModelForm
from task.models import Employee, Task, TaskDetail, Project
from datetime import date
from django.db.models import Q, Count, Max, Min, Avg
from django.contrib import messages
from django.contrib.auth.decorators import*
from users.views import*
from django.views import View
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin,PermissionRequiredMixin
from django.views.generic.base import ContextMixin
from django.views.generic import ListView,DetailView,UpdateView,DeleteView
# Create your views here.

class GreetingView(View):
    geeting='good day'

    def Get(self,request):
        return HttpResponse(self.geeting)

def is_manager(user):
    return user.groups.filter(name='Manager').exists()
def is_employee(user):
    return user.groups.filter(name='Employee').exists()

@user_passes_test(is_manager,login_url='no-permission')
def manager_dashboard(request):
    type = request.GET.get('type', 'all')

    counts = Task.objects.aggregate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='COMPLETED')),
        in_progress=Count('id', filter=Q(status='IN_PROGRESS')),
        pending=Count('id', filter=Q(status='PENDING')),
    )


    base_query = Task.objects.select_related(
        'details').prefetch_related('assigned_to')

    if type == 'completed':
        tasks = base_query.filter(status='COMPLETED')
    elif type == 'in-progress':
        tasks = base_query.filter(status='IN_PROGRESS')
    elif type == 'pending':
        tasks = base_query.filter(status='PENDING')
    elif type == 'all':
        tasks = base_query.all()

    context = {
        "tasks": tasks,
        "counts": counts
    }
    return render(request, "manger-dashboard.html", context)


#CBV for Manager dashboard
Manager=[login_required,user_passes_test(is_manager)]
@method_decorator(Manager,name='dispatch')
class ManagerDashboard(View):
    template_name='manger-dashboard.html'

    def get(self,request):
        task_type=request.GET.get('type','all')

        counts = Task.objects.aggregate(
            total=Count('id'),
            completed=Count('id', filter=Q(status='COMPLETED')),
            in_progress=Count('id', filter=Q(status='IN_PROGRESS')),
            pending=Count('id', filter=Q(status='PENDING')),
        )

        base_query = Task.objects.select_related('details').prefetch_related('assigned_to')

        if type == 'completed':
            tasks = base_query.filter(status='COMPLETED')
        elif type == 'in-progress':
            tasks = base_query.filter(status='IN_PROGRESS')
        elif type == 'pending':
            tasks = base_query.filter(status='PENDING')
        elif type == 'all':
            tasks = base_query.all()

        context = {
            "tasks": tasks,
            "counts": counts
        }

        return render (request,self.template_name,context)

    

@user_passes_test(is_employee,login_url='no-permission')
def user_dashboard(request):
    return render(request, "user-dashboard.html")

#CBV for Employee Dashboard
employee=[login_required,user_passes_test(is_employee,login_url='no-permission')]
@method_decorator(employee,name='dispatch')
class EmployeeDashboard(TemplateView):
    template_name='user-dashboard.html'

@login_required
@permission_required('task.add_task',login_url='no-permission')
def create_task(request):
    # employees = Employee.objects.all()
    task_form = TaskModelForm()  # For GET
    task_detail_form = TaskDetailModelForm()

    if request.method == "POST":
        task_form = TaskModelForm(request.POST)
        task_detail_form = TaskDetailModelForm(request.POST,request.FILES)

        if task_form.is_valid() and task_detail_form.is_valid():

            """ For Model Form Data """
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Created Successfully")
            return redirect('create-task')

    context = {"task_form": task_form, "task_detail_form": task_detail_form}
    return render(request, "task_form.html", context)


create_decorators=[login_required,permission_required('task.add_task',login_url='no-permission')]
@method_decorator(create_decorators,name="dispatch")
class CreateTask(ContextMixin,LoginRequiredMixin,PermissionRequiredMixin,View):
    """for creating task"""
    permission_required='task.add_task'
    login_url='sign-in'
    template_name='task_form.html'

    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        context['task_form']=kwargs.get('task_form',TaskModelForm())
        context['task_detail_form']=kwargs.get('task_detail_form',TaskDetailModelForm())
        return context

    def get(self,request,*args, **kwargs):
        context=self.get_context_data()
        return render(request,self.template_name,context)
    
    def post(self,request,*args, **kwargs):
        task_form = TaskModelForm(request.POST)
        task_detail_form = TaskDetailModelForm(request.POST,request.FILES)

        if task_form.is_valid() and task_detail_form.is_valid():
            task=task_form.save()
            task_detail=task_detail_form.save(commit=False)
            task_detail.task=task
            task_detail.save()
            messages.success(request, "Task Created Successfully")
            return redirect('create-task')
        context=self.get_context_data(task_form=task_form,task_detail_form=task_detail_form)
        return render(request,self.template_name,context)
    


@login_required
@permission_required('task.change_task',login_url='no-permission')
def update_task(request, id):
    task = Task.objects.get(id=id)
    task_form = TaskModelForm(instance=task)  # For GET

    # Correct way: get_or_create on Model, not Form
    task_details, created = TaskDetail.objects.get_or_create(task=task)

    if request.method == "POST":
        task_form = TaskModelForm(request.POST, instance=task)
        task_detail_form = TaskDetailModelForm(request.POST, instance=task_details)

        if task_form.is_valid() and task_detail_form.is_valid():

            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Updated Successfully")
            return redirect('update-task', id)
    else:
        task_detail_form = TaskDetailModelForm(instance=task_details)

    context = {"task_form": task_form, "task_detail_form": task_detail_form}
    return render(request, "manager-dashboard.html", context)

class UpdateView(UpdateView):
    model=Task
    form_class=TaskModelForm
    context_object_name='task'
    pk_url_kwarg='id'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["task_form"] = self.get_form()
        if hasattr(self.object,'details') and self.object.details:
            context['task_detail_form']=TaskDetailModelForm(instance=self.object.details)
        else:
            context['task_details_form']=TaskDetailModelForm()
        return context
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        task_form = TaskModelForm(request.POST, instance=self.object)

        task_detail_form = TaskDetailModelForm(
            request.POST, request.FILES, instance=getattr(self.object, 'details', None))

        if task_form.is_valid() and task_detail_form.is_valid():

            """ For Model Form Data """
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Updated Successfully")
            return redirect('update-task', self.object.id)
        return redirect('update-task', self.object.id)


@login_required
@permission_required('task.delete_task',login_url='no-permission')
def delete_task(request, id):
    if request.method == 'POST':
        task = Task.objects.get(id=id)
        task.delete()
        messages.success(request, 'Task Deleted Successfully')
        return redirect('manager-dashboard')
    else:
        messages.error(request, 'Something went wrong')
        return redirect('manager-dashboard')

#CBV for delete
delete_task_decorator = [login_required, permission_required('task.delete_task', login_url='no-permission')]
@method_decorator(delete_task_decorator, name='dispatch')
class DeleteTask(DeleteView):
    model=Task
    pk_url_kwarg=id
    success_url=reverse_lazy('manager-dashboard')

    def post(self, request, *args, **kwargs):
        self.object=self.get_object()
        messages.success(request,f"Task'{self.object}' Deleted Successfully")
        return self.delete(request,*args, **kwargs)
    
    def get(self, request, *args, **kwargs):
        messages.error(request,'Something went wrong')
        return redirect('manager-dashboard')

@login_required
@permission_required('task.view_task',login_url='no-permission')
def view_task(request):
    projects = Project.objects.annotate(
        num_task=Count('task')).order_by('num_task')
    return render(request, "show_task.html", {"projects": projects})


view_project_decorators = [login_required, permission_required(
    "projects.view_project", login_url='no-permission')]
@method_decorator(view_project_decorators,name='dispatch')
class ViewProject(ListView):
    model=Project
    context_object_name='projects'
    template_name='show_task.html'

    def get_queryset(self):
        queryset=Project.objects.annotate(num_task=Count('task')).order_by('num_task')
        return queryset


def task_details(request,task_id):
    task=Task.objects.get(id=task_id)
    status_choices = Task.STATUS_CHOICES

    if request.method == 'POST':
        selected_status = request.POST.get('task_status')
        print(selected_status)
        task.status = selected_status
        task.save()
        return redirect('task-details', task.id)
    return render(request,'task_details.html',{'task':task,'status_choices': status_choices})

view_details_decorators = [login_required, permission_required(
    "tasks.view_taks", login_url='no-permission')]
method_decorator(view_details_decorators,name='dispatch')
class TaskDetails(DetailView):
    model=Task
    template_name='task_details.html'
    context_object_name='task'
    pk_url_kwarg='task_id'
    
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context['status_choices']=Task.STATUS_CHOICES
        return context
    
    def post(self, request, *args, **kwargs):
        task = self.get_object()
        selected_status = request.POST.get('task_status')
        task.status = selected_status
        task.save()
        return redirect('task-details', task.id)
        
def dashboard(request):
    if is_manager(request.user):
        return redirect('manager-dashboard')
    elif is_employee(request.user):
        return redirect('user-dashboard')
    elif is_admin(request.user):
        return redirect('admin-dashboard')

    return redirect('no-permission')