from django.contrib import admin
from .models import Role, User, Employee
from .models import Attendance, Leave, Payroll

from django.contrib.auth import get_user_model
from .models import LeaveType, LeaveBalance, Shift
from .models import CustomUser


# ===================== ROLE ADMIN =====================
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("id", "role_key", "description", "is_active")
    list_filter = ("is_active", "role_key")
    search_fields = ("role_key", "description")



# ============= Custom user ===============================

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active')
    search_fields = ('first_name', 'last_name', 'email')
    ordering = ('-date_joined',)
    list_editable = ('role', 'is_active')  


# ===================== EMPLOYEE ADMIN =====================
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "employee_code",
        "name",
        "email",
        "phone",
        "department",
        "designation",
        "is_active",
    )
    search_fields = ("employee_code", "name", "email", "phone")
    list_filter = ("department", "designation", "is_active")




# ==========================
# Leave Type Admin
# ==========================
@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "max_per_year", "carry_forward", "requires_approval")
    list_filter = ("carry_forward", "requires_approval")
    search_fields = ("name",)


# ==========================
# Leave Balance Admin
# ==========================
@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = ("user", "leave_type", "opening_balance", "used", "remaining")
    search_fields = ("user__username", "leave_type__name")
    list_filter = ("leave_type",)

    # Auto calculate remaining balance
    def save_model(self, request, obj, form, change):
        obj.remaining = obj.opening_balance - obj.used
        super().save_model(request, obj, form, change)


# ==========================
# Actions for Leave Application
# ==========================
def approve_leaves(modeladmin, request, queryset):
    queryset.update(status="APPROVED")

def reject_leaves(modeladmin, request, queryset):
    queryset.update(status="REJECTED")

approve_leaves.short_description = "Approve selected leave applications"
reject_leaves.short_description = "Reject selected leave applications"


                   # newest first

# --------------------------
# Leave Admin
# --------------------------

User = get_user_model()



@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "start_date",
        "end_date",
        "short_reason",
        "status",
    )

    list_filter = (
        "status",
        "start_date",
        "end_date",
    )

    search_fields = (
        "user__username",
        "user__email",
        "reason",
    )

    ordering = ("-start_date",)

    list_per_page = 25

    # ✅ MUST BE INSIDE CLASS
    def short_reason(self, obj):
        if obj.reason:
            return obj.reason[:50]
        return "-"

    short_reason.short_description = "Leave Reason"



    ordering = ("-id",)
# --------------------------
# Payroll Admin
# --------------------------
@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ("user", "amount")
    search_fields = ("user__username",)
    ordering = ("-amount",)


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_time', 'end_time', 'grace_minutes')



@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'status', 'check_in', 'check_out')
    list_filter = ('status',)
    search_fields = ('user__first_name', 'user__last_name', 'user__email')