from __future__ import annotations

import os

_env = os.environ.get("DJANGO_ENV", "dev").strip().lower()
if _env in {"prod", "production"}:
    from .settings_prod import *  # noqa: F403
elif _env in {"test", "testing"}:
    from .settings_test import *  # noqa: F403
else:
    from .settings_dev import *  # noqa: F403
