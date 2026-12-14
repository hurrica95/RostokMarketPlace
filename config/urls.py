from django.conf import settings
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.static import serve
from market import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("match/", views.match, name="match"),
    path("plant/<int:pk>/", views.detail, name="detail"),
    path("new/", views.edit, name="new"),
    path("edit/<int:pk>/", views.edit, name="edit"),
    path("archive/<int:pk>/", views.archive, name="archive"),
    path("save/<int:pk>/<str:kind>/", views.toggle, name="toggle"),
    path("account/", views.account, name="account"),
    path("reply/<int:pk>/", views.reply, name="reply"),
    path("login/", LoginView.as_view(template_name="form.html"), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("signup/", views.signup, name="signup"),
]
if settings.ALLOWED_HOSTS == ["localhost", "127.0.0.1"]:
    urlpatterns.append(
        path("media/<path:path>", serve, {"document_root": settings.MEDIA_ROOT})
    )
