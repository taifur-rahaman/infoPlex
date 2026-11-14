from django.db.models import Count, Q
from django.shortcuts import render

from courses.models import Category, Course, Lesson


def home(request):
    published = Course.objects.filter(is_published=True).select_related("category").annotate(
        lesson_count=Count("modules__lessons", distinct=True))
    context = {
        "featured": published.filter(is_featured=True)[:6] or published[:6],
        "categories": Category.objects.annotate(
            course_count=Count("courses", filter=Q(courses__is_published=True))
        ).filter(course_count__gt=0),
        "stats": {
            "courses": published.count(),
            "lessons": Lesson.objects.filter(module__course__is_published=True).count(),
        },
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")


def page_not_found(request, exception):
    return render(request, "404.html", status=404)


def server_error(request):
    return render(request, "500.html", status=500)
