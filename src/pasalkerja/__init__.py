"""Question answering over Indonesian labor law."""

import os
from importlib.metadata import version

__version__ = version("pasalkerja")

# ONNX Runtime, which runs the search model, reports its use to Microsoft unless this is set
# before it loads.
os.environ.setdefault("ORT_DISABLE_TELEMETRY", "1")
