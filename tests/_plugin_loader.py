"""Load the plugin module from the repo root __init__.py.

The plugin's __init__.py lives at the repo root so it can be cloned directly
into Hermes's plugins/memory/same/ directory. For testing, we load it
explicitly via importlib since `import __init__` is not idiomatic.
"""

from __future__ import annotations

import importlib.util
import os

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_INIT_PATH = os.path.join(_REPO_ROOT, "__init__.py")

_spec = importlib.util.spec_from_file_location("hermes_same_memory", _INIT_PATH)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

# Re-export the public surface so tests can `from _plugin_loader import X`
SAMEMemoryProvider = _mod.SAMEMemoryProvider
MCPStdioClient = _mod.MCPStdioClient
_looks_like_injection = _mod._looks_like_injection
_redact_secrets = _mod._redact_secrets
