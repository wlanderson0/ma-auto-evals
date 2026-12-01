"""Moved to ``orbit_audit.l1.run``; run ``python -m orbit_audit.l1.run``.

Kept so ``python -m experiments.run`` still works: cosmos builds that command to
reproduce a run (``cosmos.reproduce``), and its CI recipes use it.
"""

from orbit_audit.l1.run import main

if __name__ == "__main__":
    main()
