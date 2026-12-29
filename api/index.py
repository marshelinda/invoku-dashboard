import sys
import os

# Tambahkan folder backend ke Python path agar import core/models/controllers terbaca
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from main import app  # type: ignore  # noqa: E402, F401