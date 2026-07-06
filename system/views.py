from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden  
from .models import Role, Permission, User, Employee
from django.db import IntegrityError
from django.contrib import messages
from .models import LeaveType, LeaveBalance
import calendar
from datetime import date
from django.db.models import Sum
from .models import Attendance, Leave, Payroll, Shift
from django.contrib.auth import get_user
from datetime import datetime, timedelta
from django.http import JsonResponse
from django.utils import timezone
from calendar import monthrange
from .models import CustomUser, Attendance
from django.views.decorators.http import require_POST

from django.contrib.auth.decorators import login_required, user_passes_test
import csv
from django.http import HttpResponse

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from django.contrib.auth.hashers import make_password

from django.db.models import  Sum
from django.utils.timezone import now


# ==========================================================
# ---------- AUTHENTICATION ----------
# ==========================================================
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")     # <-- change name if different
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "system/login.html")


@login_required

def logout_view(request):
    logout(request)
    return render(request, "system/logout.html") 


# ==========================================================
# ---------- ROLE CHECK HELPERS ----------
# ==========================================================

def is_admin(user):
    return user.role and user.role.name == "Admin"


def is_manager(user):
    return user.role and user.role.name == "Manager"


def is_staff_role(user):
    return user.role and user.role.name == "Staff"


# ==========================================================
# ---------- HOME ----------
# ==========================================================

def home_view(request):
    # Optional: get some statistics for the dashboard
    total_employees = Employee.objects.count()
    total_roles = Role.objects.count()
    total_users = User.objects.count()

    context = {
        "total_employees": total_employees,
        "total_roles": total_roles,
        "total_users": total_users,
    }
    return render(request, "system/home.html", context)


# ==========================================================
# ---------- ROLES ----------
# ==========================================================


def role_list(request):
    roles = Role.objects.all()
    return render(request, "system/role_list.html", {"roles": roles})




# CREATE ROLE without form
def role_create(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        is_active = request.POST.get("is_active") == "on"

        if name:  # check not empty
            # Avoid duplicate roles
            if not Role.objects.filter(name=name).exists():
                Role.objects.create(name=name, is_active=is_active)
                return redirect("role_list")
            else:
                error = "Role with this name already exists."
                return render(request, "system/role_form.html", {"title": "Add Role", "error": error, "name": name, "is_active": is_active})
        else:
            error = "Role name cannot be empty."
            return render(request, "system/role_form.html", {"title": "Add Role", "error": error})

    return render(request, "system/role_form.html", {"title": "Add Role"})



# UPDATE ROLE without form
def role_update(request, id):
    role = get_object_or_404(Role, id=id)

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        is_active = request.POST.get("is_active") == "on"

        if name:
            # Check for duplicate role name (excluding current role)
            if not Role.objects.filter(name=name).exclude(id=role.id).exists():
                role.name = name
                role.is_active = is_active
                role.save()
                return redirect("role_list")
            else:
                error = "Role with this name already exists."
                return render(request, "system/role_form.html", {"title": "Edit Role", "role": role, "error": error})
        else:
            error = "Role name cannot be empty."
            return render(request, "system/role_form.html", {"title": "Edit Role", "role": role, "error": error})

    return render(request, "system/role_form.html", {"title": "Edit Role", "role": role})




# DEACTIVATE ROLE
def role_deactivate(request, id):
    role = get_object_or_404(Role, id=id)
    role.is_active = False
    role.save()
    return redirect("role_list")


# ==========================================================
# ---------- PERMISSIONS ----------
# ==========================================================

@login_required
def permission_list(request):
    if not is_admin(request.user):
        return HttpResponseForbidden("Access Denied")

    permissions = Permission.objects.filter(is_active=True)
    return render(request, "permissions/list.html", {"permissions": permissions})


@login_required
def permission_create(request):
    if not is_admin(request.user):
        return HttpResponseForbidden("Access Denied")

    if request.method == "POST":
        Permission.objects.create(
            name=request.POST.get("name"),
            code=request.POST.get("code")
        )
        return redirect("permission_list")

    return render(request, "permissions/create.html")


@login_required
def permission_update(request, id):
    if not is_admin(request.user):
        return HttpResponseForbidden("Access Denied")

    permission = get_object_or_404(Permission, id=id)

    if request.method == "POST":
        permission.name = request.POST.get("name")
        permission.code = request.POST.get("code")
        permission.save()
        return redirect("permission_list")

    return render(request, "permissions/edit.html", {"permission": permission})


@login_required
def permission_deactivate(request, id):
    if not is_admin(request.user):
        return HttpResponseForbidden("Access Denied")

    permission = get_object_or_404(Permission, id=id)
    permission.is_active = False
    permission.save()
    return redirect("permission_list")


# ==========================================================
# ---------- USERS ----------
# ==========================================================


# ---------------- USER LIST ----------------
def user_list(request):
    users = User.objects.all().order_by('-id')
    return render(request, "system/user_list.html", {"users": users})


# ---------------- USER CREATE ----------------

def user_create(request):
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        email = (request.POST.get("email") or "").strip()
        phone = (request.POST.get("phone") or "").strip()
        role = (request.POST.get("role") or "").strip()
        is_active = request.POST.get("is_active") == "on"

        if not name or not email:
            error = "Name and Email are required!"
            return render(request, "system/user_form.html", {"error": error})

        if User.objects.filter(email=email).exists():
            error = "Email already exists!"
            return render(request, "system/user_form.html", {"error": error})

        User.objects.create(
            name=name,
            email=email,
            phone=phone,
            role=role,
            is_active=is_active
        )
        return redirect("user_list")

    return render(request, "system/user_form.html")


# ---------------- USER UPDATE ----------------
def user_update(request, id):
    user = get_object_or_404(User, id=id)

    if request.method == "POST":
        user.first_name = request.POST.get("name")
        user.email = request.POST.get("email")
        user.username = request.POST.get("username")
        user.save()

        messages.success(request, "User updated successfully")
        return redirect("user_list")

    return render(request, "system/user_form.html", {"title": "Edit User", "user": user})


# ---------------- USER DEACTIVATE ----------------
def user_deactivate(request, id):
    user = get_object_or_404(User, id=id)
    user.is_active = False
    user.save()

    messages.success(request, "User deactivated successfully")
    return redirect("user_list")



# ==========================================================
# ---------- EMPLOYEES ----------
# ==========================================================

@login_required
def employee_list(request):

    # Admin can see everyone
    if request.user.is_superuser:
        employees = Employee.objects.all()

    # Staff can see only themselves
    elif request.user.is_staff:
        employees = Employee.objects.filter(user=request.user)

    # Normal user – deny
    else:
        return HttpResponseForbidden("Access Denied")

    return render(request, "system/employee_list.html", {"employees": employees})


# CREATE EMPLOYEE
def employee_create(request):
    if request.method == "POST":
        code = request.POST.get("employee_code")

        # check duplicate employee_code
        if Employee.objects.filter(employee_code=code).exists():
            return render(request, "system/employee_form.html", {
                "error": "Employee code already exists. Enter different code."
            })

        try:
            Employee.objects.create(
                employee_code=code,
                name=request.POST.get("name"),
                email=request.POST.get("email"),
                phone=request.POST.get("phone"),
                department=request.POST.get("department"),
                designation=request.POST.get("designation"),
                is_active=bool(request.POST.get("is_active"))
            )
            return redirect("employee_list")

        except IntegrityError:
            return render(request, "system/employee_form.html", {
                "error": "Duplicate employee code not allowed"
            })

    return render(request, "system/employee_form.html")
    


# UPDATE EMPLOYEE
def employee_update(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == "POST":
        code = request.POST.get("employee_code")

        # avoid duplicate on others
        if Employee.objects.exclude(id=id).filter(employee_code=code).exists():
            return render(request, "system/employee_form.html", {
                "employee": employee,
                "error": "Employee code already used by another employee."
            })

        employee.employee_code = code
        employee.name = request.POST.get("name")
        employee.email = request.POST.get("email")
        employee.phone = request.POST.get("phone")
        employee.department = request.POST.get("department")
        employee.designation = request.POST.get("designation")
        employee.is_active = bool(request.POST.get("is_active"))
        employee.save()

        return redirect("employee_list")

    return render(request, "system/employee_form.html", {"employee": employee})




@login_required
def employee_deactivate(request, id):
    if not is_admin(request.user):
        return HttpResponseForbidden("Access Denied")

    employee = get_object_or_404(Employee, id=id)
    employee.status = "Inactive"
    employee.save()
    return redirect("employee_list")




#---------------------   Dashboard ------------------


def dashboard(request):

    # redirect user if not logged in (no login_required used)
    if not request.user.is_authenticated:
        return redirect('login')   # change 'login' name if different

    # always use request.user (User instance, NO error)
    user = request.user

    # ---- Attendance Count ----
    try:
        total_attendance = Attendance.objects.filter(user=user).count()
    except:
        total_attendance = 0

    # ---- Leave Count ----
    try:
        total_leaves = Leave.objects.filter(user=user).count()
    except:
        total_leaves = 0

    # ---- Salary Total ----
    try:
        total_salary = (
            Payroll.objects.filter(user=user)
            .aggregate(total=Sum("amount"))
            .get("total") or 0
        )
    except:
        total_salary = 0

    context = {
        "user": user,
        "total_attendance": total_attendance,
        "total_leaves": total_leaves,
        "total_salary": total_salary,
    }

    return render(request, "system/dashboard.html", context)

# -------------------- LEAVE (ADMIN) ---------------------



def leave_type_list(request):
    types = LeaveType.objects.all()
    return render(request, "system/leave_type_list.html", {"types": types})


def leave_type_add(request):
    if request.method == "POST":
        LeaveType.objects.create(
            name=request.POST["name"],
            max_per_year=request.POST["max_per_year"],
            carry_forward="carry" in request.POST,
            requires_approval="approval" in request.POST
        )
        return redirect("leave_type_list")

    return render(request, "system/leave_type_add.html")


# -------------------- LEAVE APPLY-----------------------


@login_required
def leave_apply(request):

    if request.method == "POST":

        leave_type_id = request.POST.get("leave_type")
        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")
        reason = request.POST.get("reason")

        leave_type = LeaveType.objects.get(id=leave_type_id)

        Leave.objects.create(
            user=request.user,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            reason=reason,
            status="PENDING",
        )

        messages.success(request, "Leave applied successfully.")
        return redirect("leave_list")

    leave_types = LeaveType.objects.all()

    return render(request, "system/leave_apply.html", {
        "leave_types": leave_types
    })

@login_required
def leave_list(request):

    leaves = Leave.objects.filter(user=request.user).order_by("-applied_on")

    return render(request, "system/leave_list.html", {
        "leaves": leaves
    })


def leave_balance(request):
    balances = LeaveBalance.objects.filter(employee=request.user)
    return render(request, "system/leave_balance.html", {"balances": balances})


# -------- Approve / Reject --------

@login_required
def leave_approve(request, id):
    leave = get_object_or_404(Leave, id=id)

    # already processed?
    if leave.status in ["APPROVED", "REJECTED"]:
        messages.error(request, "This leave request is already processed.")
        return redirect("leave_list")

    leave.status = "APPROVED"
    leave.save()

    messages.success(request, "Leave approved successfully.")
    return redirect("manager_panel")


@login_required
def leave_reject(request, id):
    leave = get_object_or_404(Leave, id=id)

    # already processed?
    if leave.status in ["APPROVED", "REJECTED"]:
        messages.error(request, "This leave request is already processed.")
        return redirect("leave_list")

    leave.status = "REJECTED"
    leave.save()

    messages.success(request, "Leave rejected successfully.")
    return redirect("manger_panel")



#---------- Calendar -------------


@login_required
def leave_calendar(request):
    today = date.today()
    year = today.year
    month = today.month

    cal = calendar.monthcalendar(year, month)
    leaves = Leave.objects.filter(
        start_date__month=month,
        start_date__year=year,
        status="APPROVED"
    )

    return render(request, "system/leave_calendar.html", {
        "calendar": cal,
        "month": month,
        "year": year,
        "leaves": leaves,
    })


#------------ manager panel -------------


@login_required
def manager_panel(request):
    # Manager sees all pending requests
    leaves = Leave.objects.filter(status="Pending").order_by("-applied_on")
    return render(request, "system/manager_panel.html", {"leaves": leaves})


#----------------- CSV --------------

def leave_report_export(request):
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="leave_report.csv"'

    writer = csv.writer(response)
    # Header row
    writer.writerow(["Employee", "Leave Type", "Start Date", "End Date", "Status", "Reason"])

    # Data rows
    for leave in Leave.objects.all():
        writer.writerow([
            leave.user.username,         # ✅ use 'user' not 'employee'
            leave.leave_type.name,       # assuming you have leave_type ForeignKey
            leave.start_date,
            leave.end_date,
            leave.status,
            leave.reason
        ])

    return response

#---------------- Attendance dashboard ------------


# =========================
# EMPLOYEE DASHBOARD
# =========================
@login_required
def dashboards(request):
    today = date.today()
    user = request.user

    # Today's attendance
    today_attendance = Attendance.objects.filter(
        user=user,
        date=today
    ).first()

    # Monthly summary
    start_month = today.replace(day=1)
    month_records = Attendance.objects.filter(
        user=user,
        date__gte=start_month,
        date__lte=today
    )

    present_count = month_records.filter(status="PRESENT").count()
    absent_count = month_records.filter(status="ABSENT").count()
    leave_count = month_records.filter(status="LEAVE").count()

    # Upcoming shifts (next 5 days)
    upcoming_shifts = []
    for i in range(1, 6):
        upcoming_shifts.append({
            "date": today + timedelta(days=i),
            "shift": Shift.objects.first()
        })

    context = {
        "today": today,
        "today_attendance": today_attendance,
        "present_count": present_count,
        "absent_count": absent_count,
        "leave_count": leave_count,
        "upcoming_shifts": upcoming_shifts,
    }

    return render(request, "system/attendance_dashboard.html", context)


# =========================
# CHECK IN
# =========================
@login_required
@require_POST
def check_in(request):
    today = date.today()
    now = timezone.now()

    attendance, created = Attendance.objects.get_or_create(
        user=request.user,
        date=today,
        defaults={
            "check_in": now,
            "status": "PRESENT",
        }
    )

    if not created and attendance.check_in:
        return redirect("attendance_dashboard")

    attendance.check_in = now
    attendance.status = "PRESENT"
    attendance.save()

    return redirect("attendance_dashboard")



# =========================
# CHECK OUT
# =========================
@login_required
def check_out(request):
    today = date.today()
    now = timezone.now()

    attendance = Attendance.objects.filter(
        user=request.user,
        date=today
    ).first()

    if attendance and not attendance.check_out:
        attendance.check_out = now

        # Worked hours calculation
        delta = now - attendance.check_in
        attendance.worked_hours = round(delta.total_seconds() / 3600, 2)

        attendance.save()

    return redirect("attendance_dashboard")


# =========================
# ATTENDANCE CALENDAR VIEW
# =========================
@login_required
def calendar_view(request):
    return render(request, "system/attendance_calendar.html")


# =========================
# CALENDAR EVENTS (JSON)
# =========================
@login_required
def attendance_calendar_events(request):
    records = Attendance.objects.filter(user=request.user)

    events = []
    for a in records:
        color = "#c9f5db"  # present
        if a.status == "ABSENT":
            color = "#ffd6d6"
        elif a.status == "LEAVE":
            color = "#d6f5dd"
        elif a.status == "HOLIDAY":
            color = "#e3f2fd"

        events.append({
            "title": a.status,
            "start": a.date.isoformat(),
            "color": color
        })

    return JsonResponse(events, safe=False)


# =========================
# REPORTS
# =========================
@login_required
def reports(request):
    records = Attendance.objects.filter(user=request.user)

    context = {
        "present": records.filter(status="PRESENT").count(),
        "absent": records.filter(status="ABSENT").count(),
        "leave": records.filter(status="LEAVE").count(),
    }

    return render(request, "system/report.html", context)


# =========================
# MANAGER – TEAM OVERVIEW
# =========================

def team_attendance(request):
    # All employees
    employees = CustomUser.objects.filter(role='employee', is_active=True)

    # Today
    today = date.today()
    attendance_today = Attendance.objects.filter(date=today)

    # Map attendance by user id
    attendance_map = {att.user.id: att for att in attendance_today}

    context = {
        "employees": employees,
        "attendance_map": attendance_map,
        "today": today,
    }
    return render(request, "system/team_attendance.html", context)


# =========================
# ADMIN – SHIFT CONFIG
# =========================

@login_required
def shift_config(request):
    # Only staff can manage shifts
    if not request.user.is_staff:
        messages.error(request, "You do not have permission to access shifts.")
        return redirect('home')

    # Handle form submission
    if request.method == "POST":
        name = request.POST.get('name')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        grace_minutes = request.POST.get('grace_minutes') or 0

        if not name or not start_time or not end_time:
            messages.error(request, "Please fill all required fields.")
            return redirect('shift_config')

        try:
            # Create new shift
            Shift.objects.create(
                name=name,
                start_time=start_time,
                end_time=end_time,
                grace_minutes=int(grace_minutes)
            )
            messages.success(request, f"Shift '{name}' created successfully!")
            return redirect('shift_config')
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return redirect('shift_config')

    # Show all shifts
    shifts = Shift.objects.all()
    return render(request, 'system/shift_list.html', {'shifts': shifts})




@login_required
def attendance_reports(request):
    # ✅ This is a CustomUser object (NOT string)
    user = request.user

    today = now().date()

    # ✅ Filter using user object
    qs = Attendance.objects.filter(
        user=user,
        date__month=today.month,
        date__year=today.year
    )

    present = qs.filter(status="PRESENT").count()
    absent = qs.filter(status="ABSENT").count()
    leave = qs.filter(status="LEAVE").count()

    context = {
        "present": present,
        "absent": absent,
        "leave": leave,
    }

    return render(request, "system/attendance_reports.html", context)



@login_required
def export_attendance_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'

    writer = csv.writer(response)

    # CSV Header
    writer.writerow([
        'Employee Name',
        'Username',
        'Date',
        'Status',
        'Check In',
        'Check Out'
    ])

    # Fetch attendance records
    records = Attendance.objects.select_related('user')

    for attendance in records:
        writer.writerow([
            attendance.user.get_full_name() if attendance.user.get_full_name() else attendance.user.username,
            attendance.user.username,
            attendance.date,
            attendance.status,
            attendance.check_in.strftime("%Y-%m-%d %H:%M") if attendance.check_in else '',
            attendance.check_out.strftime("%Y-%m-%d %H:%M") if attendance.check_out else '',
        ])

    return response



@login_required
def export_attendance_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    elements = []
    styles = getSampleStyleSheet()

    # ---------- Title ----------
    title = Paragraph(
        "<b><font size='16' color='#0a7f6f'>Attendance Report</font></b>",
        styles["Title"]
    )
    elements.append(title)

    subtitle = Paragraph(
        f"<font size='10'>Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}</font>",
        styles["Normal"]
    )
    elements.append(subtitle)
    elements.append(Paragraph("<br/>", styles["Normal"]))

    # ---------- Table Data ----------
    table_data = [
        [
            "Employee Name",
            "Username",
            "Date",
            "Status",
            "Check In",
            "Check Out"
        ]
    ]

    records = Attendance.objects.select_related("user")

    for a in records:
        table_data.append([
            a.user.get_full_name() or a.user.username,   # ✅ FIXED
            a.user.username,
            a.date.strftime("%d-%m-%Y"),
            a.status,
            a.check_in.strftime("%H:%M") if a.check_in else "-",
            a.check_out.strftime("%H:%M") if a.check_out else "-"
        ])

    # ---------- Create Table ----------
    table = Table(
        table_data,
        colWidths=[90, 70, 70, 70, 60, 60],
        repeatRows=1
    )

    # ---------- Table Style (Green Theme) ----------
    table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#c9f5db")),  # light peacock
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor("#0a7f6f")),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),

        # Body
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#f0fff3")),  # light leaf
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor("#1b8f5a")),  # parrot green
        ('ALIGN', (0, 1), (-1, -1), 'CENTER'),

        # Grid (4 corner neat table)
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#16a085")),

        # Padding
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))

    elements.append(table)

    doc.build(elements)
    return response