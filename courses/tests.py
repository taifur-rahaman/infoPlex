"""
Automated checks for the rules that matter most. Run them with:

    python manage.py test
"""
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from payments.models import Order
from quizzes.models import Attempt, Choice, Question, Quiz

from .models import Course, Enrollment, Lesson, LessonProgress, Module


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class SiteTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user("s@x.com", "pass-12345-xyz", first_name="Sam")
        self.other = User.objects.create_user("o@x.com", "pass-12345-xyz")
        self.course = Course.objects.create(title="Circuits", subtitle="s", description="d", price=1000, is_published=True)
        module = Module.objects.create(course=self.course, title="M1")
        self.preview = Lesson.objects.create(module=module, title="Intro", video_id="abc", is_free_preview=True, order=0)
        self.paid = Lesson.objects.create(module=module, title="Paid", video_id="SECRETVID", order=1)
        self.quiz = Quiz.objects.create(module=module, title="Q")
        q = Question.objects.create(quiz=self.quiz, text="2+2?")
        self.right = Choice.objects.create(question=q, text="4", is_correct=True)
        self.wrong = Choice.objects.create(question=q, text="5")

    # --- pages load ---
    def test_public_pages_load(self):
        for url in [reverse("core:home"), reverse("core:about"), reverse("courses:catalog"),
                    self.course.get_absolute_url(), reverse("accounts:login"), reverse("accounts:signup")]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_unpublished_course_is_hidden(self):
        hidden = Course.objects.create(title="Draft", subtitle="s", description="d")
        self.assertEqual(self.client.get(hidden.get_absolute_url()).status_code, 404)

    # --- video protection ---
    def test_free_preview_is_watchable_by_anyone(self):
        r = self.client.get(self.preview.get_absolute_url())
        self.assertEqual(r.status_code, 200)

    def test_paid_lesson_is_locked_without_enrollment(self):
        r = self.client.get(self.paid.get_absolute_url())
        self.assertEqual(r.status_code, 302)  # sent to login
        self.client.force_login(self.student)
        r = self.client.get(self.paid.get_absolute_url())
        self.assertRedirects(r, self.course.get_absolute_url())
        self.assertNotContains(self.client.get(self.course.get_absolute_url()), "SECRETVID")

    def test_paid_lesson_unlocks_after_enrollment(self):
        Enrollment.objects.create(user=self.student, course=self.course)
        self.client.force_login(self.student)
        self.assertContains(self.client.get(self.paid.get_absolute_url()), "SECRETVID")

    # --- payments ---
    def test_checkout_creates_pending_order_with_server_price(self):
        self.client.force_login(self.student)
        r = self.client.post(reverse("payments:checkout", args=[self.course.slug]),
                             {"bkash_number": "01712345678", "trx_id": "abc12345xy", "amount": 1})
        order = Order.objects.get()
        self.assertRedirects(r, reverse("payments:order", args=[order.pk]))
        self.assertEqual(order.amount, 1000)          # ignores any amount sent by the browser
        self.assertEqual(order.trx_id, "ABC12345XY")  # normalised to upper case
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertFalse(Enrollment.objects.exists())  # not unlocked until approved

    def test_trx_id_cannot_be_reused(self):
        Order.objects.create(user=self.other, course=self.course, amount=1000, bkash_number="01712345678", trx_id="ABC12345XY")
        self.client.force_login(self.student)
        r = self.client.post(reverse("payments:checkout", args=[self.course.slug]),
                             {"bkash_number": "01712345678", "trx_id": "abc12345xy"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "already been submitted")

    def test_approve_unlocks_and_reject_removes_access(self):
        order = Order.objects.create(user=self.student, course=self.course, amount=1000, bkash_number="01712345678", trx_id="AAAA1111")
        order.approve()
        self.assertTrue(Enrollment.objects.filter(user=self.student, course=self.course).exists())
        order.reject()
        self.assertFalse(Enrollment.objects.filter(user=self.student, course=self.course).exists())

    def test_students_cannot_see_each_others_orders(self):
        order = Order.objects.create(user=self.other, course=self.course, amount=1000, bkash_number="01712345678", trx_id="BBBB2222")
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("payments:order", args=[order.pk])).status_code, 404)

    def test_free_course_enrolls_directly(self):
        free = Course.objects.create(title="Free one", subtitle="s", description="d", price=0, is_published=True)
        self.client.force_login(self.student)
        self.client.post(reverse("courses:enroll_free", args=[free.slug]))
        self.assertTrue(Enrollment.objects.filter(user=self.student, course=free).exists())

    def test_paid_course_cannot_be_enrolled_for_free(self):
        self.client.force_login(self.student)
        self.client.post(reverse("courses:enroll_free", args=[self.course.slug]))
        self.assertFalse(Enrollment.objects.exists())

    # --- progress & quizzes ---
    def test_mark_complete_tracks_progress(self):
        enrollment = Enrollment.objects.create(user=self.student, course=self.course)
        self.client.force_login(self.student)
        r = self.client.post(reverse("courses:toggle_complete", args=[self.preview.pk]))
        self.assertRedirects(r, self.paid.get_absolute_url())  # moves on to the next lesson
        self.assertEqual(enrollment.progress_percent(), 50)

    def test_cannot_mark_complete_without_access(self):
        self.client.force_login(self.student)
        self.client.post(reverse("courses:toggle_complete", args=[self.preview.pk]))
        self.assertFalse(LessonProgress.objects.exists())

    def test_quiz_is_scored(self):
        Enrollment.objects.create(user=self.student, course=self.course)
        self.client.force_login(self.student)
        q = self.quiz.questions.get()
        r = self.client.post(reverse("quizzes:take", args=[self.quiz.pk]), {f"q{q.pk}": self.right.pk})
        attempt = Attempt.objects.get()
        self.assertRedirects(r, reverse("quizzes:result", args=[attempt.pk]))
        self.assertEqual(attempt.score, 100)
        self.assertTrue(attempt.passed)
        self.assertEqual(self.client.get(reverse("quizzes:result", args=[attempt.pk])).status_code, 200)

    def test_quiz_locked_without_enrollment(self):
        self.client.force_login(self.student)
        r = self.client.get(reverse("quizzes:take", args=[self.quiz.pk]))
        self.assertRedirects(r, self.course.get_absolute_url())

    # --- accounts ---
    def test_signup_and_dashboard(self):
        r = self.client.post(reverse("accounts:signup"), {
            "first_name": "Rafi", "email": "rafi@x.com", "phone": "",
            "password1": "Very-strong-pass-42", "password2": "Very-strong-pass-42"})
        self.assertRedirects(r, reverse("courses:dashboard"))
        self.assertContains(self.client.get(reverse("courses:dashboard")), "Rafi")

    def test_login_redirect_is_safe(self):
        r = self.client.post(reverse("accounts:signup") + "?next=https://evil.example", {
            "first_name": "E", "email": "e@x.com", "next": "https://evil.example",
            "password1": "Very-strong-pass-42", "password2": "Very-strong-pass-42"})
        self.assertRedirects(r, reverse("courses:dashboard"))
