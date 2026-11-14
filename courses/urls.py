from django.urls import path

from . import views

app_name = "courses"
urlpatterns = [
    path("courses/", views.catalog, name="catalog"),
    path("courses/<slug:slug>/", views.course_detail, name="detail"),
    path("courses/<slug:slug>/enroll/", views.enroll_free, name="enroll_free"),
    path("learn/<slug:slug>/", views.learn, name="learn"),
    path("learn/<slug:slug>/<int:lesson_id>/", views.lesson, name="lesson"),
    path("lesson/<int:lesson_id>/complete/", views.toggle_complete, name="toggle_complete"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
