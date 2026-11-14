#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Update the live site after you push new code to GitHub. In a PythonAnywhere
# Bash console:
#
#     cd ~/infoplex && bash deploy/update.sh
# ---------------------------------------------------------------------------
set -euo pipefail
cd "$(dirname "$0")/.."

git pull
.venv/bin/pip install --quiet -r requirements.txt
.venv/bin/python manage.py migrate --no-input
.venv/bin/python manage.py collectstatic --no-input --verbosity 0

# Touching the WSGI file tells PythonAnywhere to reload the website.
WSGI_FILE="/var/www/${USER}_pythonanywhere_com_wsgi.py"
if [ -f "$WSGI_FILE" ]; then
  touch "$WSGI_FILE"
  echo "✅ Updated and reloaded https://${USER}.pythonanywhere.com"
else
  echo "✅ Updated. Now press the green Reload button in the Web tab."
fi
