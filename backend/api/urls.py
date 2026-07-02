from django.urls import path

from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("charts/<str:name>.png", views.chart, name="chart"),
    path("upload/", views.upload, name="upload"),
]
