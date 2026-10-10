from django.contrib.auth import views as auth
from django.urls import path

from works import views

urlpatterns = [
    path("", views.index, name="index"),
    path("work/<int:pk>/submit/", views.submit, name="submit"),
    path("work/<int:pk>/grade/", views.grade, name="grade"),
    path("healthz/", views.health, name="health"),
    path("login/", auth.LoginView.as_view(template_name="works/login.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
]
