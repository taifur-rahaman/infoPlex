# PythonAnywhere WSGI file for InfoPlex.
#
# In the PythonAnywhere "Web" tab, click the link to your WSGI configuration
# file, delete everything in it, and paste this whole file in. Nothing to edit:
# it finds your username by itself.
import getpass
import os
import sys

project = f"/home/{getpass.getuser()}/infoplex"
if project not in sys.path:
    sys.path.insert(0, project)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
