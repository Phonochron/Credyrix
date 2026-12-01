"""Select dataset adapters through the profile registry."""

import json

from credyrix.config import PROJECT_ROOT


def select_profile(name, root=PROJECT_ROOT):
    profiles = json.loads((root / "configs/dataset_profiles.json").read_text())
    if name not in profiles:
        raise ValueError(f"Unknown dataset profile: {name}")
    profile = profiles[name]
    if not profile["enabled"]:
        raise ValueError(f"Dataset processing is suspended: {name}")
    return profile
