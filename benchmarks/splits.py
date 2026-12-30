"""Dataset splits that keep related photos together."""

import random
from collections import defaultdict
from collections.abc import Mapping


def group_split(groups: Mapping[str, str], test_fraction: float, seed: int) -> dict[str, list[str]]:
    """Split items into "dev" and "test" without separating any group.

    `groups` maps each item to its scene. Large groups are placed first, each into the split
    that is furthest below its target size.
    """
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    members: dict[str, list[str]] = defaultdict(list)
    for item, group in groups.items():
        members[group].append(item)

    order = sorted(members)
    random.Random(seed).shuffle(order)
    order.sort(key=lambda g: len(members[g]), reverse=True)

    target = {"dev": len(groups) * (1 - test_fraction), "test": len(groups) * test_fraction}
    split: dict[str, list[str]] = {"dev": [], "test": []}
    for group in order:
        name = max(split, key=lambda s: (target[s] - len(split[s])) / target[s])
        split[name].extend(members[group])
    return {name: sorted(items) for name, items in split.items()}
