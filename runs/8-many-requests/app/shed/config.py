"""Settings: defaults, and on top of them the file shed.toml in the current folder."""
import copy
import tomllib
from pathlib import Path

DEFAULTS = {
    "library": {"name": "Tool Shed", "open_days": ["tue", "thu", "sat"], "holidays": []},
    "loan": {"days": 14, "max_renewals": 2},
    "fees": {"per_day": 50, "damage_share": 40},
    "deposit": {"share": 20},
    "remind": {"days_before": 3},
    "backup": {"keep": 5},
}


def load(folder="."):
    settings = copy.deepcopy(DEFAULTS)
    path = Path(folder) / "shed.toml"
    if path.exists():
        with path.open("rb") as f:
            for section, values in tomllib.load(f).items():
                settings.setdefault(section, {}).update(values)
    return settings
