"""Keep the dependencies installed in production aligned with their requirements."""

from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]


def requirements(path):
    return [
        Requirement(line.removesuffix("\\").strip())
        for line in path.read_text().splitlines()
        if line and not line.startswith(("#", " ", "\t"))
    ]


@pytest.mark.parametrize(
    "requirement", requirements(ROOT / "requirements.txt"), ids=str
)
def test_production_lock_satisfies_requirement(requirement):
    locked = {
        canonicalize_name(item.name): item
        for item in requirements(ROOT / "requirements.lock")
    }
    pin = locked[canonicalize_name(requirement.name)]
    specifiers = list(pin.specifier)
    assert len(specifiers) == 1, f"{pin} must have exactly one version pin"
    assert specifiers[0].operator == "==", f"{pin} must use an exact version pin"
    assert requirement.specifier.contains(specifiers[0].version), (
        f"{pin} does not satisfy {requirement}; regenerate requirements.lock with uv"
    )
