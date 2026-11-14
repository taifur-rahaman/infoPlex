#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# One-time setup on PythonAnywhere. Run it in a PythonAnywhere *Bash console*:
#
#     cd ~/infoplex && bash deploy/pythonanywhere_setup.sh
#
# It creates the Python environment, installs Django etc., writes the private
# settings file (.env), creates the database and collects the CSS/JS files.
# Safe to run again: it never overwrites an existing .env or database.
# ---------------------------------------------------------------------------
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DOMAIN="${USER}.pythonanywhere.com"
cd "$PROJECT_DIR"

# 1. Pick the newest Python that Django 6.1 supports (3.12+).
PYTHON=""
for v in 3.14 3.13 3.12; do
  if command -v "python$v" >/dev/null 2>&1; then PYTHON="python$v"; break; fi
done
if [ -z "$PYTHON" ]; then
  echo "❌ Python 3.12 or newer was not found. Ask for help."; exit 1
fi
echo "✅ Using $PYTHON"

# 2. Private Python environment for this project, with all packages.
if [ ! -d .venv ]; then
  "$PYTHON" -m venv .venv
fi
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt
echo "✅ Packages installed"

# 3. Private settings file. A new random SECRET_KEY is generated here.
if [ ! -f .env ]; then
  SECRET=$(.venv/bin/python -c "import secrets; print(secrets.token_urlsafe(50))")
  cat > .env <<ENV
DEBUG=False
SECRET_KEY=$SECRET
ALLOWED_HOSTS=$DOMAIN
CSRF_TRUSTED_ORIGINS=https://$DOMAIN
# PythonAnywhere handles HTTPS itself (turn on "Force HTTPS" in the Web tab).
SECURE_SSL_REDIRECT=False

# Your business details — edit these with:  nano ~/infoplex/.env
BKASH_NUMBER=01XXXXXXXXX
BKASH_ACCOUNT_TYPE=Personal
CONTACT_EMAIL=hello@example.com
ENV
  chmod 600 .env
  echo "✅ Created .env (edit it to set your real bKash number)"
else
  echo "ℹ️  .env already exists, left unchanged"
fi

# 4. Database tables + static files.
.venv/bin/python manage.py migrate --no-input
.venv/bin/python manage.py collectstatic --no-input --verbosity 0
echo "✅ Database and static files ready"

cat <<DONE

==========================================================================
 Setup finished. Now, in the PythonAnywhere "Web" tab, use these values:

   Source code:     $PROJECT_DIR
   Working dir:     $PROJECT_DIR
   Virtualenv:      $PROJECT_DIR/.venv

   Static files:    URL /static/   →  Directory $PROJECT_DIR/staticfiles
                    URL /media/    →  Directory $PROJECT_DIR/media

 WSGI file: replace everything in it with the contents of
   $PROJECT_DIR/deploy/wsgi_pythonanywhere.py

 Then create your admin login:
   cd $PROJECT_DIR && .venv/bin/python manage.py createsuperuser
==========================================================================
DONE
