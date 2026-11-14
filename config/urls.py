"""
The site's URL map: which address goes to which app.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "InfoPlex Admin"
admin.site.site_title = "InfoPlex Admin"
admin.site.index_title = "Manage courses, students and payments"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("payments.urls")),
    path("", include("quizzes.urls")),
    path("", include("courses.urls")),
    path("", include("core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "core.views.page_not_found"
handler500 = "core.views.server_error"
