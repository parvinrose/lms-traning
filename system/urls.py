from django.urls import path
from . import views

urlpatterns = [

    # ---------- AUTH ----------
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # ----------- HOME ----------
    path("home/", views.home_view, name="home"),

    # ----------- ROLES ----------
    path("roles/", views.role_list, name="role_list"),
    path("roles/add/", views.role_create, name="role_create"),
    path("roles/<int:id>/edit/", views.role_update, name="role_update"),
    path("roles/<int:id>/deactivate/", views.role_deactivate, name="role_deactivate"),

    # ---------- USERS ----------
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_create, name="user_create"),
    path("users/<int:id>/edit/", views.user_update, name="user_update"),
    path("users/<int:id>/deactivate/", views.user_deactivate, name="user_deactivate"),

    # ----------- EMPLOYEES ----------
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/add/", views.employee_create, name="employee_create"),
    path("employees/<int:id>/edit/", views.employee_update, name="employee_update"),
    path("employees/<int:id>/deactivate/", views.employee_deactivate, name="employee_deactivate"),

    # ------------- LEAVE ------------
    
    path("dashboard/", views.dashboard, name="dashboard"),

    # Leave Type (Admin)
    path("leave/types/", views.leave_type_list, name="leave_type_list"),
    path("leave/types/add/", views.leave_type_add, name="leave_type_add"),

    # Leave operations
    path("leave/apply/", views.leave_apply, name="leave_apply"),
    path("leave/list/", views.leave_list, name="leave_list"),
    path("leave/balance/", views.leave_balance, name="leave_balance"),
    path("leave/approve/<int:id>/", views.leave_approve, name="leave_approve"),
    path("leave/reject/<int:id>/", views.leave_reject, name="leave_reject"),
    path("leave/calendar/", views.leave_calendar, name="leave_calendar"),
    path("manager/panel/", views.manager_panel, name="manager_panel"),
    path("leave/reports/export/", views.leave_report_export, name="leave_report_export"),

    # --------------------- Attendance-----------

    
    # Attendance Dashboard
    path('dashboards/', views.dashboards, name='attendance_dashboard'),
    # Check In / Check Out
    path('checkin/', views.check_in, name='checkin'),
    path('checkout/', views.check_out, name='checkout'),
    # Calendar & Reports
    path('calendar/', views.calendar_view, name='attendance_calendar'),
    path('report/', views.reports, name='attendance_report'),
    # Calendar Events API
    path('calendar/events/', views.attendance_calendar_events, name='attendance_calendar_events'),
    path('team/', views.team_attendance, name="team_attendance"),
    path('shifts/', views.shift_config, name="shift_config"),
    # reports
    path('reports/', views.attendance_reports, name='attendance_reports'),
    path('reports/export/csv/', views.export_attendance_csv, name='attendance_export_csv'),
    path('reports/export/pdf/', views.export_attendance_pdf, name='attendance_export_pdf'),

]


