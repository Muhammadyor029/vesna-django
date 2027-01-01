from django.urls import path

from . import views

app_name = "accounts"
urlpatterns = [
    path("", views.home, name="home"),
    path("kirish/", views.AccountLogin.as_view(), name="login"),
    path("royxatdan-otish/", views.signup, name="signup"),
    path("parol/", views.AccountPasswordChange.as_view(), name="password"),
    path("chiqish/", views.AccountLogout.as_view(), name="logout"),
]
