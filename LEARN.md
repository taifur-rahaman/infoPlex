# Learning InfoPlex: a guided tour

You know HTML, CSS and basic JavaScript. This guide connects what you know to the rest of the project, so you can read the code, change it and grow it.

Work through it in order. Each stop has a **"Try it"** task.

---

## 0. The big picture

Your HTML/CSS/JS runs **in the browser**. A site with logins and payments also needs code **on the server**: code that remembers students, checks passwords and decides who may watch which video. That's what Django (written in Python) does.

Every time someone opens a page, this happens:

```
Browser asks for /courses/python-programming-for-beginners/
   │
   ▼
config/urls.py       "which code handles this address?"  → courses/urls.py → views.course_detail
   │
   ▼
courses/views.py     the view: fetch the course from the database, check if the student owns it
   │
   ▼
courses/models.py    the model: describes the data (what a Course *is*)
   │
   ▼
templates/courses/detail.html   HTML with blanks, e.g. {{ course.title }}, filled in with the data
   │
   ▼
Browser receives normal HTML + static/css/main.css + static/js/main.js
```

**URL → View → Model → Template.** Remember these four words. Every feature in this project follows that path.

---

## 1. Templates: HTML you already know

Open `templates/core/home.html`. It's HTML with a few extras:

| You see | It means |
|---|---|
| `{{ course.title }}` | Print a value |
| `{% if user.is_authenticated %} … {% endif %}` | Show this part only if… |
| `{% for course in featured %} … {% endfor %}` | Repeat for every item |
| `{% extends "base.html" %}` + `{% block content %}` | Use the shared layout (navbar + footer) and fill in the middle |
| `{% include "partials/course_card.html" %}` | Paste in a reusable piece |
| `{% url 'courses:catalog' %}` | The address of a page, by name, so links never break |
| `{{ course.price\|taka }}` | A *filter*: format the value (here: ৳1,500) |
| `{% icon "play" %}` | Our own tag, which inserts an SVG icon (see `core/templatetags/ui.py`) |

**Try it:** change the big heading on the home page ("Learn it properly…") to your own words. Save, refresh the browser. No restart needed.

---

## 2. CSS: the design system

Open `static/css/main.css`. The top section, `:root { … }`, holds the **design tokens**: every colour, radius and font in one place.

**Try it:** change `--indigo`, `--violet` and `--fuchsia` to different colours and watch the whole site's gradient change.

---

## 3. JavaScript: small and plain

`static/js/main.js` is ordinary JavaScript: the mobile menu, the account dropdown, the scroll fade-in animation, the "Copy" button for the bKash number and the quiz timer. Each part is numbered and commented.

**Try it:** change the toast messages to disappear after 3 seconds instead of 6.

---

## 4. Python: just enough

Before going further, spend a few days on Python basics: variables, `if`, `for`, functions, lists, dictionaries and classes. It reads almost like English:

```python
def greet(name):
    if name:
        return f"Hello, {name}!"
    return "Hello!"
```

---

## 5. Models: describing your data

Open `courses/models.py`. Each `class` becomes a **table** in the database, and each field becomes a **column**:

```python
class Course(models.Model):
    title = models.CharField(max_length=160)          # short text
    price = models.PositiveIntegerField(default=0)    # a whole number ≥ 0
    is_published = models.BooleanField(default=False) # yes/no
```

Relationships:

- `Module.course = ForeignKey(Course)`: each module belongs to one course, and a course has many modules.
- `Enrollment(user, course)`: the "ticket" that lets a student watch a course.

**When you change a model, run two commands:**

```bash
python manage.py makemigrations   # Django writes the instructions to change the database
python manage.py migrate          # …and applies them
```

**Try it:** add a field `language = models.CharField(max_length=20, default="Bangla")` to `Course`, run the two commands, then open a course in the admin panel. The new field is already there.

---

## 6. The admin panel: free superpowers

`courses/admin.py`, `payments/admin.py`… These few lines produce the whole `/admin/` interface. `list_display` picks the table columns, `list_filter` adds the sidebar filters, and `inlines` lets you edit modules inside a course.

The "Approve" button for payments is an **admin action** in `payments/admin.py`. It calls `order.approve()` in `payments/models.py`, which creates the Enrollment.

---

## 7. Views: the logic

Open `courses/views.py` and find `def lesson(...)`. In plain words, it says:

1. Find the course and lesson, or show "404 not found".
2. If the lesson isn't a free preview and the student isn't enrolled → send them to the course page.
3. Work out the previous and next lessons, and which lessons are completed.
4. Render `templates/courses/lesson.html` with all of that.

The rule that protects your paid videos is the function `user_has_access()` at the bottom of `courses/models.py`. Because the video ID is only put into the page when that check passes, nobody can find it in the page source without paying.

`@login_required` above a view means "only for logged-in users".

---

## 8. Forms & security

`payments/forms.py` checks the bKash number and TrxID **on the server**. Never trust the browser: the order's price is set from the database (`order.amount = course.price`), not from anything the browser sends.

`{% csrf_token %}` inside every `<form method="post">` protects students from fake forms on other websites. Django rejects POSTs without it.

---

## 9. Tests: a safety net

`courses/tests.py` checks the important rules automatically: paid lessons stay locked, approving a payment unlocks the course, a TrxID can't be reused, and so on.

```bash
python manage.py test
```

Run it before every deploy. If you break something important, a test will tell you.

---

## 10. Your roadmap from here

Small features to build yourself, roughly easiest first:

1. **Contact page** with a form (new view + URL + template).
2. **Course reviews**: a `Review` model (user, course, rating 1–5, comment), shown on the course page.
3. **Certificates**: when a course reaches 100%, show a printable certificate page.
4. **Email on approval**: send the student an email when their order is approved (`django.core.mail.send_mail`).
5. **Coupons**: a `Coupon` model and a field on checkout.
6. **Automatic bKash payments** using the bKash Tokenized Checkout API (needs a bKash merchant account).

Stuck? Log the problem in your Problem log, then compare with how similar code in this project is written.

**Best next resource:** the official Django tutorial, *"Writing your first Django app"*, at docs.djangoproject.com. After it, every file here will look familiar.
