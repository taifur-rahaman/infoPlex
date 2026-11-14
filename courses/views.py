from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from payments.models import Order

from .models import Category, Course, Enrollment, Lesson, LessonProgress, user_has_access


def catalog(request):
    courses = Course.objects.filter(is_published=True).select_related("category").annotate(
        lesson_count=Count("modules__lessons", distinct=True))

    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    level = request.GET.get("level", "")
    price = request.GET.get("price", "")
    sort = request.GET.get("sort", "")

    if q:
        courses = courses.filter(Q(title__icontains=q) | Q(subtitle__icontains=q) | Q(description__icontains=q))
    if category:
        courses = courses.filter(category__slug=category)
    if level:
        courses = courses.filter(level=level)
    if price == "free":
        courses = courses.filter(price=0)
    elif price == "paid":
        courses = courses.filter(price__gt=0)
    courses = courses.order_by({"new": "-created_at", "price_low": "price", "price_high": "-price"}.get(sort, "-is_featured"), "title")

    page = Paginator(courses, 9).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "courses/catalog.html", {
        "page": page,
        "categories": Category.objects.all(),
        "levels": Course.Level.choices,
        "filters": {"q": q, "category": category, "level": level, "price": price, "sort": sort},
        "querystring": params.urlencode(),
    })


def _modules_with_lessons(course):
    return course.modules.select_related("quiz").prefetch_related(
        Prefetch("lessons", queryset=Lesson.objects.order_by("order", "id")))


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    modules = _modules_with_lessons(course)
    enrollment = pending_order = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if not enrollment:
            pending_order = Order.objects.filter(user=request.user, course=course,
                                                 status=Order.Status.PENDING).first()
    return render(request, "courses/detail.html", {
        "course": course,
        "modules": modules,
        "lesson_count": course.lessons().count(),
        "enrollment": enrollment,
        "has_access": user_has_access(request.user, course),
        "pending_order": pending_order,
        "related": Course.objects.filter(is_published=True, category=course.category).exclude(pk=course.pk)
            .annotate(lesson_count=Count("modules__lessons", distinct=True))[:3] if course.category else [],
    })


@login_required
@require_POST
def enroll_free(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    if not course.is_free:
        return redirect("payments:checkout", slug=course.slug)
    Enrollment.objects.get_or_create(user=request.user, course=course)
    messages.success(request, f"You're enrolled in {course.title}. Enjoy! 🚀")
    return redirect("courses:learn", slug=course.slug)


@login_required
def learn(request, slug):
    """'Continue' button: jump to the lesson the student was last on."""
    course = get_object_or_404(Course, slug=slug)
    enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
    lesson = enrollment.resume_lesson() if enrollment else course.first_lesson()
    if not lesson:
        messages.info(request, "Lessons for this course are coming soon.")
        return redirect(course)
    return redirect(lesson)


def lesson(request, slug, lesson_id):
    course = get_object_or_404(Course, slug=slug)
    lesson = get_object_or_404(Lesson.objects.select_related("module"), pk=lesson_id, module__course=course)

    if not course.is_published and not request.user.is_staff:
        return redirect("courses:catalog")
    if not (lesson.is_free_preview or user_has_access(request.user, course)):
        if not request.user.is_authenticated:
            messages.info(request, "Log in or create an account to start learning.")
            return redirect_to_login(request.get_full_path())
        messages.info(request, "Enroll in this course to watch this lesson.")
        return redirect(course)

    modules = _modules_with_lessons(course)
    ordered = list(course.lessons().order_by("module__order", "module_id", "order", "id"))
    index = next(i for i, item in enumerate(ordered) if item.pk == lesson.pk)

    done_ids = set()
    enrollment = None
    if request.user.is_authenticated:
        done_ids = set(LessonProgress.objects.filter(user=request.user, lesson__module__course=course)
                       .values_list("lesson_id", flat=True))
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if enrollment and enrollment.last_lesson_id != lesson.pk:
            enrollment.last_lesson = lesson
            enrollment.save(update_fields=["last_lesson"])

    return render(request, "courses/lesson.html", {
        "course": course,
        "lesson": lesson,
        "modules": modules,
        "prev_lesson": ordered[index - 1] if index > 0 else None,
        "next_lesson": ordered[index + 1] if index + 1 < len(ordered) else None,
        "done_ids": done_ids,
        "is_done": lesson.pk in done_ids,
        "enrollment": enrollment,
        "progress": round(100 * len(done_ids) / len(ordered)) if ordered else 0,
        "position": index + 1,
        "total": len(ordered),
    })


@login_required
@require_POST
def toggle_complete(request, lesson_id):
    lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=lesson_id)
    course = lesson.module.course
    if not user_has_access(request.user, course):
        return redirect(course)
    progress, created = LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
    if not created:
        progress.delete()
        return redirect(lesson)

    # Finished: move on to the next lesson automatically.
    ordered = list(course.lessons().order_by("module__order", "module_id", "order", "id"))
    index = ordered.index(lesson)
    if index + 1 < len(ordered):
        return redirect(ordered[index + 1])
    messages.success(request, f"🎉 You finished every lesson in {course.title}!")
    return redirect("courses:dashboard")


@login_required
def dashboard(request):
    enrollments = list(Enrollment.objects.filter(user=request.user).select_related("course", "last_lesson"))
    in_progress = [e for e in enrollments if e.progress_percent() < 100]
    return render(request, "courses/dashboard.html", {
        "enrollments": enrollments,
        "continue_enrollment": in_progress[0] if in_progress else None,
        "completed_count": sum(1 for e in enrollments if e.progress_percent() == 100),
        "lessons_done": LessonProgress.objects.filter(user=request.user).count(),
        "orders": Order.objects.filter(user=request.user).select_related("course")[:10],
        "attempts": request.user.quiz_attempts.select_related("quiz")[:5],
    })
