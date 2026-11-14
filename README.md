# InfoPlex

Video course website for Bangladeshi students: course catalog, student accounts, bKash checkout with admin approval, protected video lessons, progress tracking and module quizzes.

Built with **Django** (Python) and plain **HTML, CSS and JavaScript**. There is no front-end build step: open any file in `templates/` or `static/` and edit it.

New to Django? Read **[LEARN.md](LEARN.md)**. It walks through how every piece works.

---

## Run it on your computer

You only need to do steps 1–4 once.

```bash
cd ~/Projects/infoplex

# 1. Create a private Python environment for this project and install Django etc.
python3 -m venv .venv
source .venv/bin/activate          # your prompt now starts with (.venv)
pip install -r requirements.txt

# 2. Local settings
cp .env.example .env               # contains DEBUG=True

# 3. Create the database tables
python manage.py migrate

# 4. Create YOUR admin account (you'll be asked for an email and password)
python manage.py createsuperuser

# Optional: sample courses + a demo student to click around with
python manage.py seed_demo
```

Then every time you want to work on the site:

```bash
cd ~/Projects/infoplex
source .venv/bin/activate
python manage.py runserver
```

Open <http://127.0.0.1:8000>. The admin panel is at <http://127.0.0.1:8000/admin/>.

Demo student (only after `seed_demo`): `student@demo.local` / `learn-demo-2026`

Run the automated tests: `python manage.py test`

---

## Running the business (no code needed)

Everything happens in the **admin panel** (`/admin/`):

| Task | Where |
|---|---|
| Add a subject | Categories → Add |
| Add a course | Courses → Add. Fill in the details, tick **Is published** when it's ready |
| Add modules | At the bottom of the course page |
| Add lessons | Open a module (click "Change") → add lessons with their YouTube video ID |
| Add a quiz | Quizzes → Add → pick the module → add questions → open each question to add choices |
| **Approve a payment** | Orders → tick the order → Action: **Approve** → Go. The student gets access instantly |
| Reject a payment | Orders → tick → **Reject**. Optionally write a note the student will see |
| Give someone a course for free | Enrollments → Add |

**YouTube video ID:** in `https://www.youtube.com/watch?v=dQw4w9WgXcQ` the ID is `dQw4w9WgXcQ`. Upload course videos as **Unlisted**, not Public.

> ⚠️ Unlisted YouTube videos can be shared by anyone who copies the link. When you have paying students, consider a protected video host such as **Bunny Stream** or **Vimeo**. Lessons already support both: change the lesson's *Provider*.

**Checking a bKash payment:** open your bKash app → Statement, find the TrxID the student submitted, and check that the amount matches. Then approve.

---

## Putting it online

**Free & always on:** PythonAnywhere. Follow **[deploy/PYTHONANYWHERE.md](deploy/PYTHONANYWHERE.md)**.

### Alternative: Render

1. Push this project to GitHub.
2. On [render.com](https://render.com): **New → Blueprint** → choose the repo. It reads `render.yaml` and creates the web service and a PostgreSQL database.
3. In the web service's **Environment** tab, set `BKASH_NUMBER` and `CONTACT_EMAIL`.
4. When the deploy finishes, open the service's **Shell** tab and run `python manage.py createsuperuser`.
5. Log in at `https://<your-app>.onrender.com/admin/` and add your real courses.

Free-plan notes: the site "sleeps" after 15 minutes without visitors (the first visit then takes ~1 minute), and the free database expires after a limited time. Check Render's current terms. Move to a paid plan before real students rely on it.

Custom domain: add it in Render → Settings → Custom Domains, then add it to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.

**Never** run `seed_demo` on the live site (it refuses anyway), and never commit `.env`.

---

## Project map

```
config/      settings.py (configuration), urls.py (address → app)
core/        home page, about page, template helpers (icons, ৳ prices)
accounts/    custom User (email login), sign up, profile, password reset
courses/     Category, Course, Module, Lesson, Enrollment, LessonProgress
payments/    Order (bKash) + approve/reject
quizzes/     Quiz, Question, Choice, Attempt
templates/   all HTML pages
static/      css/main.css, js/main.js, img/
```
