"""
A Quiz belongs to one Module. It has Questions; each Question has Choices,
and exactly one Choice is correct. Each time a student submits, we save an
Attempt with their score.
"""
from django.conf import settings
from django.db import models
from django.urls import reverse

from courses.models import Module


class Quiz(models.Model):
    module = models.OneToOneField(Module, on_delete=models.CASCADE, related_name="quiz")
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    pass_percent = models.PositiveIntegerField(default=60)
    time_limit_minutes = models.PositiveIntegerField(default=0, help_text="0 means no time limit.")

    class Meta:
        verbose_name_plural = "quizzes"

    def __str__(self):
        return self.title

    @property
    def course(self):
        return self.module.course

    def get_absolute_url(self):
        return reverse("quizzes:take", args=[self.pk])

    def best_attempt(self, user):
        return self.attempts.filter(user=user).order_by("-score", "-created_at").first()


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    explanation = models.TextField(blank=True, help_text="Shown after submitting, to explain the answer.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text[:70]

    def correct_choice(self):
        return self.choices.filter(is_correct=True).first()


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveIntegerField(help_text="Percentage, 0–100.")
    correct = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    answers = models.JSONField(default=dict, help_text="question id → chosen choice id")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} · {self.quiz} · {self.score}%"

    @property
    def passed(self):
        return self.score >= self.quiz.pass_percent
