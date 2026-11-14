"""
Fill the LOCAL database with sample courses so the site has something to show.

    python manage.py seed_demo

It refuses to run when DEBUG is off, so demo accounts can never end up on
the live website. Replace the sample courses with your real ones in /admin/.
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User
from courses.models import Category, Course, Lesson, Module
from quizzes.models import Choice, Question, Quiz

CATEGORIES = [
    ("Electrical", "resistor"), ("Programming", "code"), ("Electronics", "chip"),
    ("Mathematics", "sigma"), ("Physics", "atom"),
]

COURSES = [
    {
        "title": "Electrical Circuits from Zero", "category": "Electrical", "icon": "resistor", "theme": "violet",
        "price": 1200, "old_price": 2000, "level": "beginner", "featured": True,
        "subtitle": "Voltage, current, resistance and Ohm's law, explained so it finally clicks.",
        "outcomes": "Understand voltage, current and resistance\nSolve circuits with Ohm's law\nAnalyse series and parallel circuits\nUse Kirchhoff's laws with confidence",
        "requirements": "Basic algebra\nCuriosity, no prior electrical knowledge needed",
        "modules": [
            ("Getting started", ["What is electricity?", "Voltage, current & resistance", "Units and symbols"]),
            ("Ohm's law", ["Ohm's law, explained", "Solving your first circuit", "Power and energy"]),
            ("Circuit analysis", ["Series circuits", "Parallel circuits", "Kirchhoff's laws"]),
        ],
        "quiz": ("Ohm's law check", 1, [
            ("A 10 Ω resistor has 2 A flowing through it. What is the voltage across it?", ["5 V", "12 V", "20 V", "0.2 V"], 2, "V = I × R = 2 × 10 = 20 V."),
            ("Which unit measures electrical resistance?", ["Volt", "Ohm", "Ampere", "Watt"], 1, "Resistance is measured in ohms (Ω)."),
            ("If voltage stays the same and resistance doubles, the current…", ["Doubles", "Stays the same", "Halves", "Becomes zero"], 2, "I = V / R, so doubling R halves I."),
        ]),
    },
    {
        "title": "Python Programming for Beginners", "category": "Programming", "icon": "code", "theme": "blue",
        "price": 1500, "old_price": None, "level": "beginner", "featured": True,
        "subtitle": "Write real programs in Python, starting from your very first line of code.",
        "outcomes": "Write and run Python programs\nUse variables, loops and functions\nWork with lists and dictionaries\nBuild small projects on your own",
        "requirements": "A computer with internet",
        "modules": [
            ("Python basics", ["Installing Python", "Your first program", "Variables and types"]),
            ("Control flow", ["If statements", "Loops", "Functions"]),
            ("Data structures", ["Lists", "Dictionaries", "Mini project: grade calculator"]),
        ],
        "quiz": ("Python basics quiz", 0, [
            ("What does print(2 + 3 * 2) show?", ["10", "8", "12", "7"], 1, "Multiplication happens first: 3 × 2 = 6, then 2 + 6 = 8."),
            ("Which keyword defines a function in Python?", ["func", "function", "def", "define"], 2, "Functions start with def."),
        ]),
    },
    {
        "title": "Digital Electronics Essentials", "category": "Electronics", "icon": "chip", "theme": "teal",
        "price": 1800, "old_price": 2500, "level": "intermediate", "featured": True,
        "subtitle": "Logic gates, Boolean algebra and the building blocks of every computer.",
        "outcomes": "Work with binary and hexadecimal\nUse all the basic logic gates\nSimplify circuits with Boolean algebra\nDesign simple combinational circuits",
        "requirements": "Basic maths",
        "modules": [
            ("Number systems", ["Binary numbers", "Hexadecimal", "Conversions"]),
            ("Logic gates", ["AND, OR, NOT", "NAND & NOR", "Truth tables"]),
        ],
        "quiz": None,
    },
    {
        "title": "SSC Physics: Complete Course", "category": "Physics", "icon": "atom", "theme": "amber",
        "price": 0, "old_price": None, "level": "beginner", "featured": True,
        "subtitle": "Every chapter of SSC physics, with clear explanations and solved problems.",
        "outcomes": "Understand every SSC physics chapter\nSolve board-exam style problems\nBuild a strong base for HSC",
        "requirements": "",
        "modules": [
            ("Motion", ["Speed and velocity", "Acceleration", "Equations of motion"]),
            ("Force", ["Newton's laws", "Friction"]),
        ],
        "quiz": None,
    },
    {
        "title": "Mathematics for Engineers", "category": "Mathematics", "icon": "sigma", "theme": "rose",
        "price": 2200, "old_price": None, "level": "advanced", "featured": False,
        "subtitle": "Calculus, linear algebra and complex numbers for CSE & EEE students.",
        "outcomes": "Differentiate and integrate with confidence\nWork with matrices and vectors\nUse complex numbers in AC circuits",
        "requirements": "HSC-level maths",
        "modules": [
            ("Calculus refresher", ["Limits", "Derivatives", "Integrals"]),
            ("Linear algebra", ["Matrices", "Determinants"]),
        ],
        "quiz": None,
    },
    {
        "title": "Arduino & Microcontrollers", "category": "Electronics", "icon": "transistor", "theme": "teal",
        "price": 2500, "old_price": 3500, "level": "intermediate", "featured": True,
        "subtitle": "Build real projects: blink LEDs, read sensors and control motors.",
        "outcomes": "Program an Arduino board\nRead sensors and control outputs\nBuild three complete projects",
        "requirements": "An Arduino Uno (or compatible) board",
        "modules": [
            ("Setup", ["Meet the Arduino", "Installing the IDE", "Blink!"]),
            ("Inputs & outputs", ["Buttons", "Sensors", "Motors"]),
        ],
        "quiz": None,
    },
]


class Command(BaseCommand):
    help = "Create sample courses and a demo student (local development only)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo only runs with DEBUG=True. Never on the live site.")

        cats = {}
        for order, (name, icon) in enumerate(CATEGORIES):
            cats[name], _ = Category.objects.get_or_create(name=name, defaults={"icon": icon, "order": order})

        for data in COURSES:
            course, created = Course.objects.get_or_create(title=data["title"], defaults={
                "category": cats[data["category"]], "icon": data["icon"], "theme": data["theme"],
                "price": data["price"], "old_price": data["old_price"], "level": data["level"],
                "subtitle": data["subtitle"], "outcomes": data["outcomes"], "requirements": data["requirements"],
                "description": f"{data['subtitle']}\n\nThis is a sample course created by seed_demo. "
                               "Edit or delete it in the admin panel and add your real courses.",
                "instructor_name": "InfoPlex Team",
                "instructor_bio": "Engineers and teachers who love making hard topics simple.",
                "is_published": True, "is_featured": data["featured"],
            })
            if not created:
                continue
            modules = []
            for m_order, (m_title, lessons) in enumerate(data["modules"]):
                module = Module.objects.create(course=course, title=m_title, order=m_order)
                modules.append(module)
                for l_order, l_title in enumerate(lessons):
                    Lesson.objects.create(
                        module=module, title=l_title, order=l_order, duration_minutes=8 + (l_order * 4) % 11,
                        is_free_preview=(m_order == 0 and l_order == 0),
                        notes="Add your lesson summary, links and homework here." if l_order == 0 else "",
                    )
            if data["quiz"]:
                q_title, module_index, questions = data["quiz"]
                quiz = Quiz.objects.create(module=modules[module_index], title=q_title, time_limit_minutes=5)
                for q_order, (text, choices, correct, why) in enumerate(questions):
                    question = Question.objects.create(quiz=quiz, text=text, explanation=why, order=q_order)
                    for c_index, c_text in enumerate(choices):
                        Choice.objects.create(question=question, text=c_text, is_correct=(c_index == correct))

        if not User.objects.filter(email="student@demo.local").exists():
            User.objects.create_user("student@demo.local", "learn-demo-2026", first_name="Demo", last_name="Student")

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("  Demo student: student@demo.local / learn-demo-2026")
        self.stdout.write("  Create your admin login with: python manage.py createsuperuser")
