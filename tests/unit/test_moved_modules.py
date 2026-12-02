"""The ``experiments`` modules kept after the L2 code moved into ``orbit_audit``."""

import ast
from pathlib import Path

REPO = Path(__file__).parents[2]


def test_old_scenario_imports_still_resolve():
    # Scenarios written by earlier L2 audits import these names from experiments.scenarios,
    # and their code is hash-checked, so the old module must keep exporting them.
    import experiments.scenarios as old
    import orbit_audit.scenarios as new

    for name in ("Scenario", "Phase", "RoundResult", "phased_rounds", "in_phase",
                 "team_setup", "build_team", "end_run", "Probe", "SCENARIOS"):
        assert getattr(old, name) is getattr(new, name)


def test_saved_written_scenarios_import_only_what_the_shim_exports():
    import experiments.scenarios as old

    for path in (REPO / "experiments" / "l2" / "briefs").rglob("scenarios/*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module == "experiments.scenarios":
                for alias in node.names:
                    assert hasattr(old, alias.name), (path, alias.name)


def test_python_m_experiments_run_is_the_runner():
    # cosmos builds `python -m experiments.run` to reproduce a run.
    import experiments.run as old
    import orbit_audit.l1.run as new

    assert old.main is new.main


def test_the_auditor_package_still_exports_the_l0_and_l1_auditors():
    import orbit_audit.auditor as old
    import orbit_audit.l1 as new

    for name in old.__all__:
        assert getattr(old, name) is getattr(new, name)
