from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal



# ===================== ROLE CHOICES =====================
ROLE_CHOICES = (
    ("ADMIN", "Admin"),
    ("HR", "HR"),
    ("MANAGER", "Manager"),
    ("EMPLOYEE", "Employee"),
    ("INTERN", "Intern"),
)


# ===================== ROLE TABLE =====================
class Role(models.Model):
    role_key = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        unique=True
    )
    description = models.CharField(max_length=200, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        # Shows readable role name
        return dict(ROLE_CHOICES).get(self.role_key, self.role_key)
    

#=============Custom user ===============

class CustomUser(models.Model):
    ROLE_CHOICES = (
        ('employee', 'Employee'),
        ('manager', 'Manager'),
        ('admin', 'Admin'),
    )

    # Basic user info
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"


# ===================== PERMISSION TABLE =====================
class Permission(models.Model):
    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# ===================== USER TABLE =====================
class User(models.Model):
    name = models.CharField(max_length=100, default="Unknown")
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

# ===================== EMPLOYEE TABLE =====================
class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)

    employee_code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)

    department = models.CharField(max_length=100, blank=True, null=True)
    designation = models.CharField(max_length=100, blank=True, null=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.employee_code} - {self.name}"


# ======================= LEAVE ===============================

class LeaveType(models.Model):
    name = models.CharField(max_length=50)
    max_per_year = models.IntegerField()
    carry_forward = models.BooleanField(default=False)
    requires_approval = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class LeaveBalance(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    opening_balance = models.FloatField(default=0)
    used = models.FloatField(default=0)
    remaining = models.FloatField(default=0)

    def __str__(self):
        return f"{self.user} - {self.leave_type}"



class Leave(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE, null=True, blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, default="PENDING")
    applied_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.status}"



class Payroll(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

# ========================
# Shift
# ========================
class Shift(models.Model):
    name = models.CharField(max_length=50, unique=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    grace_minutes = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name
    

# =============== Attendance ==================

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('LATE', 'Late'),
        ('ABSENT', 'Absent'),
        ('HALF_DAY', 'Half Day'),
        ('LEAVE', 'On Leave'),
        ('HOLIDAY', 'Holiday'),
    ]

    # ✅ Always use AUTH_USER_MODEL (prevents ValueError issues)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendances"
    )

    # ✅ Use DateField (no auto_now_add → reports & filters need flexibility)
    date = models.DateField()

    # ✅ Shift reference (safe even if shift is deleted)
    shift = models.ForeignKey(
        Shift,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendances"
    )

    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ABSENT'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'date')   # ✅ One record per day
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} | {self.date} | {self.status}"



    # =========================
    # Auto calculate work hours
    # =========================
    def calculate_worked_hours(self):
        if self.check_in and self.check_out:
            duration = self.check_out - self.check_in
            hours = Decimal(duration.total_seconds() / 3600)
            self.worked_hours = round(hours, 2)

    def save(self, *args, **kwargs):
        self.calculate_worked_hours()
        super().save(*args, **kwargs)

    # =========================
    # SAFE string method
    # =========================
    def __str__(self):
        return f"{self.user} | {self.date} | {self.status}"
