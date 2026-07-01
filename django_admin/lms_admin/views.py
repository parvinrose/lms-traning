"""
Django Admin Panel Views
All admin functionality: dashboard, users, courses, enrollments, reports
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.core.paginator import Paginator
import json

from .models import LMSUser, Course, Lesson, Enrollment, Progress

# ─── Auth Views ──────────────────────────────────────────────

def admin_login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')


    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")


        user = authenticate(
            request,
            username=username,
            password=password
        )


        if user is not None:

            if user.is_staff:
                login(request, user)
                return redirect("dashboard")

            else:
                messages.error(
                    request,
                    "You don't have admin permission."
                )

        else:
            messages.error(
                request,
                "Invalid username or password."
            )


    return render(
        request,
        "admin/login.html"
    )


@login_required
def admin_logout(request):
    logout(request)
    return redirect('admin_login')


# ─── Dashboard ───────────────────────────────────────────────

@login_required
def dashboard(request):
    stats = {
        'total_users': LMSUser.objects.filter(is_active=True).count(),
        'total_students': LMSUser.objects.filter(role='student', is_active=True).count(),
        'total_instructors': LMSUser.objects.filter(role='instructor', is_active=True).count(),
        'total_courses': Course.objects.count(),
        'published_courses': Course.objects.filter(status='published').count(),
        'total_enrollments': Enrollment.objects.filter(status='active').count(),
        'completed_enrollments': Enrollment.objects.filter(status='completed').count(),
    }

    # Top enrolled courses for chart
    top_courses = Course.objects.annotate(
        enroll_count=Count('enrollments', filter=Q(enrollments__status='active'))
    ).order_by('-enroll_count')[:5]

    # Recent enrollments
    recent_enrollments = Enrollment.objects.select_related('user', 'course').order_by('-enrolled_on')[:10]

    # Enrollment by month (last 6 months)
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models.functions import TruncMonth

    monthly_data = (
        Enrollment.objects
        .filter(enrolled_on__gte=timezone.now() - timedelta(days=180))
        .annotate(month=TruncMonth('enrolled_on'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    chart_labels = [item['month'].strftime('%b %Y') for item in monthly_data]
    chart_data = [item['count'] for item in monthly_data]

    context = {
        'stats': stats,
        'top_courses': top_courses,
        'recent_enrollments': recent_enrollments,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
    }
    return render(request, 'admin/dashboard.html', context)


# ─── User Management ─────────────────────────────────────────

@login_required
def user_list(request):
    role_filter = request.GET.get('role', '')
    search = request.GET.get('search', '')

    users = LMSUser.objects.all()
    if role_filter:
        users = users.filter(role=role_filter)
    if search:
        users = users.filter(Q(name__icontains=search) | Q(email__icontains=search))

    paginator = Paginator(users, 15)
    page = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'admin/users/list.html', {
        'page_obj': page,
        'role_filter': role_filter,
        'search': search,
    })


@login_required
def user_create(request):
    if request.method == 'POST':
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        role = request.POST.get('role', 'student')
        password = request.POST.get('password', '')

        if LMSUser.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
        elif len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
        else:
            LMSUser.objects.create(
                name=name,
                email=email,
                role=role,
                password_hash=pwd_context.hash(password)
            )
            messages.success(request, f'User "{name}" created successfully.')
            return redirect('user_list')

    return render(request, 'admin/users/form.html', {'action': 'Create'})


@login_required
def user_edit(request, user_id):
    lms_user = get_object_or_404(LMSUser, id=user_id)

    if request.method == 'POST':
        lms_user.name = request.POST.get('name', lms_user.name).strip()
        lms_user.email = request.POST.get('email', lms_user.email).strip()
        lms_user.role = request.POST.get('role', lms_user.role)
        lms_user.is_active = request.POST.get('is_active') == 'on'

        new_password = request.POST.get('password', '').strip()
        if new_password:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            lms_user.password_hash = pwd_context.hash(new_password)

        lms_user.save()
        messages.success(request, f'User "{lms_user.name}" updated successfully.')
        return redirect('user_list')

    return render(request, 'admin/users/form.html', {'action': 'Edit', 'lms_user': lms_user})


@login_required
def user_delete(request, user_id):
    lms_user = get_object_or_404(LMSUser, id=user_id)
    if request.method == 'POST':
        name = lms_user.name
        lms_user.delete()
        messages.success(request, f'User "{name}" deleted.')
    return redirect('user_list')


# ─── Course Management ───────────────────────────────────────

@login_required
def course_list(request):
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')

    courses = Course.objects.select_related('instructor').annotate(
        enrollment_count=Count('enrollments'),
        lesson_count=Count('lessons')
    )

    if status_filter:
        courses = courses.filter(status=status_filter)
    if search:
        courses = courses.filter(Q(title__icontains=search) | Q(description__icontains=search))

    paginator = Paginator(courses.order_by('-created_at'), 10)
    page = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'admin/courses/list.html', {
        'page_obj': page,
        'status_filter': status_filter,
        'search': search,
    })


@login_required
def course_create(request):
    instructors = LMSUser.objects.filter(role__in=['instructor', 'admin'], is_active=True)

    if request.method == 'POST':
        Course.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            instructor_id=request.POST.get('instructor_id'),
            status=request.POST.get('status', 'draft'),
            thumbnail=request.POST.get('thumbnail', ''),
            price=request.POST.get('price', 0),
        )
        messages.success(request, 'Course created successfully.')
        return redirect('course_list')

    return render(request, 'admin/courses/form.html', {
        'action': 'Create',
        'instructors': instructors
    })


@login_required
def course_edit(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    instructors = LMSUser.objects.filter(role__in=['instructor', 'admin'], is_active=True)

    if request.method == 'POST':
        course.title = request.POST.get('title')
        course.description = request.POST.get('description')
        course.instructor_id = request.POST.get('instructor_id')
        course.status = request.POST.get('status')
        course.thumbnail = request.POST.get('thumbnail', '')
        course.price = request.POST.get('price', 0)
        course.save()
        messages.success(request, 'Course updated successfully.')
        return redirect('course_list')

    lessons = course.lessons.all().order_by('order_index')
    return render(request, 'admin/courses/form.html', {
        'action': 'Edit',
        'course': course,
        'instructors': instructors,
        'lessons': lessons
    })


@login_required
def course_delete(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == 'POST':
        title = course.title
        course.delete()
        messages.success(request, f'Course "{title}" deleted.')
    return redirect('course_list')


# ─── Enrollment Management ───────────────────────────────────

@login_required
def enrollment_list(request):
    search = request.GET.get('search', '')
    enrollments = Enrollment.objects.select_related('user', 'course', 'progress')

    if search:
        enrollments = enrollments.filter(
            Q(user__name__icontains=search) |
            Q(course__title__icontains=search)
        )

    paginator = Paginator(enrollments.order_by('-enrolled_on'), 15)
    page = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'admin/enrollments/list.html', {
        'page_obj': page,
        'search': search,
    })


# ─── Reports ─────────────────────────────────────────────────

@login_required
def reports(request):
    # Top courses by enrollment
    top_courses = Course.objects.annotate(
        enroll_count=Count('enrollments', filter=Q(enrollments__status='active'))
    ).order_by('-enroll_count')[:10]

    top_courses_data = [
        {'title': c.title, 'enrollments': c.enroll_count}
        for c in top_courses
    ]

    context = {
        'top_courses': top_courses,
        'top_courses_json': json.dumps(top_courses_data),
    }
    return render(request, 'admin/reports.html', context)
