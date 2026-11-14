from django.contrib import admin

from .models import Category, Course, Enrollment, Lesson, LessonProgress, Module


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["icon", "name", "order"]
    list_display_links = ["name"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ["name"]}


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 1
    show_change_link = True  # click through to add lessons


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "level", "price", "is_published", "is_featured", "student_count"]
    list_filter = ["is_published", "is_featured", "category", "level"]
    list_editable = ["is_published", "is_featured"]
    search_fields = ["title", "subtitle"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [ModuleInline]
    fieldsets = [
        ("Basics", {"fields": ["title", "slug", "category", "level", "subtitle", "description"]}),
        ("Selling points", {"fields": ["outcomes", "requirements"]}),
        ("Price", {"fields": ["price", "old_price"]}),
        ("Look", {"fields": ["cover", "theme", "icon", "preview_video_id"]}),
        ("Instructor", {"fields": ["instructor_name", "instructor_bio"]}),
        ("Visibility", {"fields": ["is_published", "is_featured"]}),
    ]

    @admin.display(description="Students")
    def student_count(self, obj):
        return obj.enrollments.count()


class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 1
    fields = [("title", "order"), ("provider", "video_id"), ("duration_minutes", "is_free_preview"), "notes"]


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "order"]
    list_filter = ["course"]
    inlines = [LessonInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ["user", "course", "created_at"]
    list_filter = ["course"]
    search_fields = ["user__email", "course__title"]
    autocomplete_fields = ["user"]
    raw_id_fields = ["last_lesson"]


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ["user", "lesson", "completed_at"]
    search_fields = ["user__email"]
