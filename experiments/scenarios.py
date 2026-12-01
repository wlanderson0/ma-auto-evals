"""Moved to ``orbit_audit.scenarios``; import it from there.

Kept because scenarios written by L2 audits before the move import this module, and
their code is checked against its hash, so it cannot be edited (``--continue`` and
``--analysis-only`` load them again).
"""

from orbit_audit.scenarios import *  # noqa: F403
