from django.urls import path
from . import views

urlpatterns = [
    path("branches/", views.branch_list, name="branch_list"),
    path("branches/add/", views.branch_create, name="branch_create"),
    path("branches/<int:pk>/edit/", views.branch_update, name="branch_update"),
    path("branches/<int:pk>/delete/", views.branch_delete, name="branch_delete"),
]
