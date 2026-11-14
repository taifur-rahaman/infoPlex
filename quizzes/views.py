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
    })
