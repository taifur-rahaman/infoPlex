from django.contrib import admin

from .models import Attempt, Choice, Question, Quiz


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    show_change_link = True  # open a question to add its choices


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ["title", "module", "pass_percent", "time_limit_minutes", "question_count"]
    list_filter = ["module__course"]
    inlines = [QuestionInline]

    @admin.display(description="Questions")
    def question_count(self, obj):
        return obj.questions.count()


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4
    max_num = 6


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "quiz", "order"]
    list_filter = ["quiz"]
    inlines = [ChoiceInline]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ["user", "quiz", "score", "correct", "total", "created_at"]
    list_filter = ["quiz"]
    readonly_fields = ["user", "quiz", "score", "correct", "total", "answers", "created_at"]
