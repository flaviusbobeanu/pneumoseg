"""Smoke test: proves pytest runs and the installed pneumoseg package imports."""

import pneumoseg


def test_package_version_matches_pyproject() -> None:
    assert pneumoseg.__version__ == "0.1.0"
