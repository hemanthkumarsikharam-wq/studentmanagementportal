from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Avg, Count, Max, Q
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import AccountCreationForm, StudentFilterForm, StudentForm
from .models import Student


class HomeView(TemplateView):
    template_name = "home.html"


class AccountCreateView(SuccessMessageMixin, CreateView):
    form_class = AccountCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")
    success_message = "Account created. You can now sign in."


class StudentListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "student_records.view_student"
    model = Student
    template_name = "student_records/student_list.html"
    context_object_name = "students"
    paginate_by = 12

    def get_queryset(self):
        queryset = super().get_queryset().select_related("course")
        filter_data = self.request.GET.copy()
        filter_data.setdefault("ordering", "name")
        self.filter_form = StudentFilterForm(filter_data)
        if self.filter_form.is_valid():
            filters = self.filter_form.cleaned_data
            query = filters["q"].strip()
            if query:
                queryset = queryset.filter(
                    Q(student_id__icontains=query)
                    | Q(name__icontains=query)
                    | Q(course__name__icontains=query)
                    | Q(email__icontains=query)
                )
            if filters["course"]:
                queryset = queryset.filter(course=filters["course"])
            if filters["min_marks"] is not None:
                queryset = queryset.filter(marks__gte=filters["min_marks"])
            if filters["max_marks"] is not None:
                queryset = queryset.filter(marks__lte=filters["max_marks"])
            ordering = filters["ordering"] or "name"
            queryset = queryset.order_by(ordering, "student_id")
        else:
            queryset = queryset.order_by("name", "student_id")
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        filters = self.filter_form.cleaned_data if self.filter_form.is_valid() else {}
        context["filter_form"] = self.filter_form
        context["query"] = filters.get("q", "")
        context["student_stats"] = self.object_list.aggregate(
            total=Count("pk"),
            average_marks=Avg("marks"),
            highest_marks=Max("marks"),
        )
        query_params = self.request.GET.copy()
        query_params.pop("page", None)
        context["pagination_query"] = query_params.urlencode()
        return context


class StudentCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    SuccessMessageMixin,
    CreateView,
):
    permission_required = "student_records.add_student"
    model = Student
    form_class = StudentForm
    template_name = "student_records/student_form.html"
    success_url = reverse_lazy("student_records:student-list")
    success_message = "Student %(name)s was added."

    @transaction.atomic
    def form_valid(self, form):
        return super().form_valid(form)


class StudentUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    SuccessMessageMixin,
    UpdateView,
):
    permission_required = "student_records.change_student"
    model = Student
    form_class = StudentForm
    template_name = "student_records/student_form.html"
    success_url = reverse_lazy("student_records:student-list")
    success_message = "Student %(name)s was updated."

    @transaction.atomic
    def form_valid(self, form):
        return super().form_valid(form)


class StudentDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "student_records.delete_student"
    model = Student
    template_name = "student_records/student_confirm_delete.html"
    success_url = reverse_lazy("student_records:student-list")

    @transaction.atomic
    def form_valid(self, form):
        messages.success(self.request, f"Student {self.object.name} was deleted.")
        return super().form_valid(form)
