"""Direct overlap for one class and a fixed set of required axes."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Overlap:
    matches: int
    eligible: int
    total: int
    valid_draws: int
    invalid_draws: int

    @property
    def pairs(self):
        return self.eligible * self.valid_draws

    @property
    def overlap_pct(self):
        return 100 * self.matches / self.pairs if self.pairs else None

    @property
    def coverage_pct(self):
        return 100 * self.eligible / self.total if self.total else None

    @property
    def reason(self):
        if not self.eligible:
            return "no eligible strains"
        if not self.valid_draws:
            return "no valid draws"
        return None


def _finite(value):
    return type(value) in (int, float) and isfinite(value)


def score(axes, strains, draws) -> Overlap:
    """Use inclusive ranges and equal weights for pre-reviewed growth records.

    Callers supply one row per class member and handle physical validity,
    units and comparability before scoring. Missing bounds make a row
    ineligible. Missing or nonfinite required values invalidate a draw.
    """
    if not axes or len(set(axes)) != len(axes):
        raise ValueError("Required axes must be nonempty and unique")

    seen = set()
    eligible = []
    for row in strains:
        strain_id = row["strain_id"]
        if not strain_id or strain_id in seen:
            raise ValueError(f"Empty or duplicate strain ID {strain_id!r}")
        seen.add(strain_id)
        bounds = {}
        for axis in axes:
            interval = row["bounds"].get(axis)
            if interval is None:
                continue
            low, high = interval
            if low is None or high is None:
                continue
            if not (_finite(low) and _finite(high) and low <= high):
                raise ValueError(f"Invalid {axis} bounds for {strain_id}")
            bounds[axis] = (low, high)
        if len(bounds) == len(axes):
            eligible.append(bounds)

    matches = valid = invalid = 0
    for draw in draws:
        if not all(_finite(draw.get(axis)) for axis in axes):
            invalid += 1
            continue
        valid += 1
        for bounds in eligible:
            if all(low <= draw[axis] <= high for axis, (low, high) in bounds.items()):
                matches += 1

    return Overlap(matches, len(eligible), len(seen), valid, invalid)
