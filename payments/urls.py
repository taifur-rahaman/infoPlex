from django.urls import path

from . import views

app_name = "payments"
urlpatterns = [
    path("checkout/<slug:slug>/", views.checkout, name="checkout"),
    path("orders/<int:pk>/", views.order_detail, name="order"),
]
