import math

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from courses.models import user_has_access

from .models import Attempt, Quiz


@login_required
def take(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related("module__course"), pk=pk)
    course = quiz.module.course
    if not user_has_access(request.user, course):
        return redirect(course)
    questions = list(quiz.questions.prefetch_related("choices"))

    if request.method == "POST":
        answers, correct = {}, 0
        for question in questions:
            chosen = request.POST.get(f"q{question.pk}")
            choice = next((c for c in question.choices.all() if str(c.pk) == chosen), None)
            if choice:
                answers[str(question.pk)] = choice.pk
                correct += choice.is_correct
        total = len(questions)
        attempt = Attempt.objects.create(
            user=request.user, quiz=quiz, answers=answers, correct=correct, total=total,
            score=round(100 * correct / total) if total else 0,
        )
        return redirect("quizzes:result", pk=attempt.pk)

    return render(request, "quizzes/take.html", {
        "quiz": quiz, "course": course, "questions": questions,
        "best": quiz.best_attempt(request.user),
    })


@login_required
def result(request, pk):
    attempt = get_object_or_404(Attempt.objects.select_related("quiz__module__course"), pk=pk, user=request.user)
    quiz = attempt.quiz
    review = []
    for question in quiz.questions.prefetch_related("choices"):
        chosen_id = attempt.answers.get(str(question.pk))
        review.append({
            "question": question,
            "choices": [{"choice": c, "chosen": c.pk == chosen_id} for c in question.choices.all()],
            "is_correct": any(c.is_correct and c.pk == chosen_id for c in question.choices.all()),
        })
    return render(request, "quizzes/result.html", {
        "attempt": attempt, "quiz": quiz, "course": quiz.module.course, "review": review,
        "gauge": _gauge(attempt.score, quiz.pass_percent),
    })


def _point(percent, radius, cx=120, cy=120):
    """Where `percent` (0–100) sits on a half-circle meter face."""
    angle = math.radians(180 - 1.8 * percent)
    return round(cx + radius * math.cos(angle), 1), round(cy - radius * math.sin(angle), 1)


def _gauge(score, pass_percent):
    """Numbers for the analog meter on the result page."""
    ticks = []
    for value in range(0, 101, 10):
        x1, y1 = _point(value, 92)
        x2, y2 = _point(value, 80 if value % 50 == 0 else 85)
        ticks.append((x1, y1, x2, y2))
    px, py = _point(pass_percent, 98)
    return {
        "ticks": ticks,
        "pass_x": px, "pass_y": py,
        "large": 1 if pass_percent > 100 else 0,
        "angle": round(-90 + 1.8 * score, 1),
    }
