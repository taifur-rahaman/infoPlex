"""
Courses are built like a book:

    Course  ->  Module (a chapter)  ->  Lesson (one video)

An Enrollment says "this student may watch this course".
LessonProgress remembers which lessons a student has finished.
"""
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True, blank=True)
    icon = models.CharField(max_length=20, default="chip", help_text="A circuit symbol name (resistor, capacitor, diode, led, inductor, transistor, chip, wave, ac, opamp, battery, switch, lamp, motor, ground, antenna, bolt, code, sigma, atom, shield-lock) or an emoji.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    class Theme(models.TextChoices):
        # The colour of the course's cover when there is no cover image.
        VIOLET = "violet", "Electric cyan"
        BLUE = "blue", "Signal blue"
        TEAL = "teal", "PCB green"
        AMBER = "amber", "Copper"
        ROSE = "rose", "Warning red"

    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="courses")
    subtitle = models.CharField(max_length=220, help_text="One sentence shown on course cards.")
    description = models.TextField(help_text="Full description shown on the course page.")
    outcomes = models.TextField(blank=True, help_text="What students will learn. One point per line.")
    requirements = models.TextField(blank=True, help_text="What students need first. One point per line.")
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.BEGINNER)
    price = models.PositiveIntegerField(default=0, help_text="In Taka (৳). 0 means free.")
    old_price = models.PositiveIntegerField(null=True, blank=True, help_text="Optional crossed-out price.")
    cover = models.ImageField(upload_to="covers/", blank=True)
    theme = models.CharField(max_length=10, choices=Theme.choices, default=Theme.VIOLET)
    icon = models.CharField(max_length=20, default="chip", help_text="Symbol on the cover when there is no image: resistor, capacitor, diode, led, inductor, transistor, chip, wave, ac, opamp, battery, switch, lamp, motor, ground, antenna, bolt, code, sigma, atom, shield-lock (or an emoji).")
    instructor_name = models.CharField(max_length=120, blank=True)
    instructor_bio = models.TextField(blank=True)
    preview_video_id = models.CharField(max_length=64, blank=True, help_text="YouTube video ID for the free trailer.")
    is_published = models.BooleanField(default=False, help_text="Only published courses appear on the site.")
    is_featured = models.BooleanField(default=False, help_text="Featured courses appear on the home page.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:50]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("courses:detail", args=[self.slug])

    @property
    def is_free(self):
        return self.price == 0

    @property
    def outcome_list(self):
        return [line.strip() for line in self.outcomes.splitlines() if line.strip()]

    @property
    def requirement_list(self):
        return [line.strip() for line in self.requirements.splitlines() if line.strip()]

    def lessons(self):
        return Lesson.objects.filter(module__course=self)

    def first_lesson(self):
        return self.lessons().order_by("module__order", "order", "id").first()

    @property
    def total_minutes(self):
        return self.lessons().aggregate(total=models.Sum("duration_minutes"))["total"] or 0

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return round(100 * (self.old_price - self.price) / self.old_price)
        return 0


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=160)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.course.title} · {self.title}"


class Lesson(models.Model):
    class Provider(models.TextChoices):
        YOUTUBE = "youtube", "YouTube"
        VIMEO = "vimeo", "Vimeo"
        BUNNY = "bunny", "Bunny Stream (full embed URL)"

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=160)
    provider = models.CharField(max_length=10, choices=Provider.choices, default=Provider.YOUTUBE)
    video_id = models.CharField(
        max_length=300, blank=True,
        help_text="YouTube/Vimeo: just the video ID. Bunny: the full embed URL.",
    )
    notes = models.TextField(blank=True, help_text="Text shown under the video (summary, links, homework).")
    duration_minutes = models.PositiveIntegerField(default=10)
    order = models.PositiveIntegerField(default=0)
    is_free_preview = models.BooleanField(default=False, help_text="Anyone can watch this lesson, even without buying.")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    @property
    def course(self):
        return self.module.course

    def get_absolute_url(self):
        return reverse("courses:lesson", args=[self.module.course.slug, self.pk])

    @property
    def embed_url(self):
        """The URL the video player (an <iframe>) loads."""
        if not self.video_id:
            return ""
        if self.provider == self.Provider.YOUTUBE:
            return f"https://www.youtube-nocookie.com/embed/{self.video_id}?rel=0&modestbranding=1"
        if self.provider == self.Provider.VIMEO:
            return f"https://player.vimeo.com/video/{self.video_id}"
        return self.video_id  # Bunny: already a full URL


class Enrollment(models.Model):
    """Permission for one student to watch one course."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    created_at = models.DateTimeField(auto_now_add=True)
    last_lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["user", "course"], name="one_enrollment_per_course")]

    def __str__(self):
        return f"{self.user} → {self.course}"

    def completed_count(self):
        return LessonProgress.objects.filter(user=self.user, lesson__module__course=self.course).count()

    def progress_percent(self):
        total = self.course.lessons().count()
        return round(100 * self.completed_count() / total) if total else 0

    def resume_lesson(self):
        """The lesson to continue with: the last one opened, else the first unfinished one."""
        if self.last_lesson:
            return self.last_lesson
        done = LessonProgress.objects.filter(user=self.user).values("lesson_id")
        lessons = self.course.lessons().order_by("module__order", "module_id", "order", "id")
        return lessons.exclude(pk__in=done).first() or lessons.first()


class LessonProgress(models.Model):
    """A row here means: this student finished this lesson."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress")
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "lesson"], name="one_progress_per_lesson")]
        verbose_name_plural = "lesson progress"

    def __str__(self):
        return f"{self.user} finished {self.lesson}"


def user_has_access(user, course):
    """The one rule that protects paid videos: is this student enrolled?"""
    if not user.is_authenticated:
        return False
    if user.is_staff:
        return True
    return Enrollment.objects.filter(user=user, course=course).exists()
