"""Point the app's store at a throwaway DB before askdocs.app is imported."""

import os
import tempfile

os.environ.setdefault("ASKDOCS_DB", os.path.join(tempfile.gettempdir(), "askdocs-apitest.db"))
