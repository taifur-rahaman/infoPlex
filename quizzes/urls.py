from django.urls import path

from . import views

app_name = "quizzes"
urlpatterns = [
    path("quiz/<int:pk>/", views.take, name="take"),
    path("quiz/result/<int:pk>/", views.result, name="result"),
]
