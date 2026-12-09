from django.urls import path
from . import views

urlpatterns = [
    path("<str:module>/<str:action>/", views.api_handler, name="api_handler"),
]