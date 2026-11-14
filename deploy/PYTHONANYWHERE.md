# Putting InfoPlex online with PythonAnywhere (free)

Your site will live at **`https://YOURUSERNAME.pythonanywhere.com`**. It never sleeps.

Free plan rules: log in to PythonAnywhere at least once every 3 months (they email you a reminder), and press "Run until 3 months from today" on the Web tab when asked.

---

## Part 1: Create the account (2 min)

1. Go to <https://www.pythonanywhere.com> → **Pricing & signup** → **Create a Beginner account** (free).
2. Your **username becomes your web address**, so choose it carefully (e.g. `infoplex` → `infoplex.pythonanywhere.com`).
3. Confirm your email.

## Part 2: Copy the code from GitHub (1 min)

1. Open the **Consoles** tab → **Bash**. A black terminal opens in your browser.
2. Paste this (use your real repo address) and press Enter:

   ```bash
   git clone https://github.com/taifur-rahaman/infoplex.git ~/infoplex
   ```

   If the repo is private, GitHub will ask for your username and a **personal access token** as the password (GitHub → Settings → Developer settings → Personal access tokens).

## Part 3: Run the setup script (3–5 min)

In the same console:

```bash
cd ~/infoplex && bash deploy/pythonanywhere_setup.sh
```

Wait for **"Setup finished"**. Keep this console open: it shows the exact values for Part 4.

Then create your admin login (email + password):

```bash
.venv/bin/python manage.py createsuperuser
```

## Part 4: Create the web app (3 min)

1. Open the **Web** tab → **Add a new web app** → Next.
2. Choose **Manual configuration** (⚠️ **not** "Django") → pick the **newest Python** offered (3.12 or higher) → Next.
3. On the Web tab page, fill in, using the values printed by the setup script:

   | Section | Field | Value |
   |---|---|---|
   | Code | Source code | `/home/YOURUSERNAME/infoplex` |
   | Code | Working directory | `/home/YOURUSERNAME/infoplex` |
   | Virtualenv | Path | `/home/YOURUSERNAME/infoplex/.venv` |
   | Static files | URL `/static/` | Directory `/home/YOURUSERNAME/infoplex/staticfiles` |
   | Static files | URL `/media/` | Directory `/home/YOURUSERNAME/infoplex/media` |
   | Security | Force HTTPS | **Enabled** |

4. In the **Code** section, click the **WSGI configuration file** link. **Delete everything** in that file, then paste in the whole contents of `deploy/wsgi_pythonanywhere.py` (below). Click **Save**.

   ```python
   import getpass
   import os
   import sys

   project = f"/home/{getpass.getuser()}/infoplex"
   if project not in sys.path:
       sys.path.insert(0, project)

   os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

   from django.core.wsgi import get_wsgi_application

   application = get_wsgi_application()
   ```

5. Go back to the Web tab and press the big green **Reload** button.
6. Open **`https://YOURUSERNAME.pythonanywhere.com`** 🎉

## Part 5: Make it yours

- **bKash number & contact email:** in a Bash console run `nano ~/infoplex/.env`, change `BKASH_NUMBER` and `CONTACT_EMAIL`, press `Ctrl+O`, Enter, `Ctrl+X`, then **Reload** on the Web tab.
- **Add courses:** `https://YOURUSERNAME.pythonanywhere.com/admin/`

---

## Updating the live site later

1. On your computer: make changes → commit → `git push`.
2. On PythonAnywhere, in a Bash console:

   ```bash
   cd ~/infoplex && bash deploy/update.sh
   ```

## Backups

All your data (students, payments, courses) is in one file: `~/infoplex/db.sqlite3`. Download it now and then from the **Files** tab.

## Something's wrong?

- **"Something went wrong" or an error page:** Web tab → **Error log** (the newest lines are at the bottom). Copy the last ~20 lines and ask for help.
- **Page has no styling:** check the `/static/` mapping in Part 4, run `bash deploy/update.sh`, then Reload.
- **"Bad Request (400)":** the address you opened isn't in `ALLOWED_HOSTS` in `~/infoplex/.env`.
