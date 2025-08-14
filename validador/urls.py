from django.urls import path
from . import views

urlpatterns = [
    path("validations/", views.validation_ticket, name="validation")
]
