"""Copies of the data files."""
import shutil

from .store import FILES


def make(store, today, config):
    """Copy all files to data/backup/<day> and drop the oldest copies."""
    root = store.folder / "backup"
    target = root / today.isoformat()
    target.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        if store.path(name).exists():
            shutil.copy2(store.path(name), target / f"{name}.json")
    copies = sorted(folder for folder in root.iterdir() if folder.is_dir())
    for folder in copies[: -config["backup"]["keep"]]:
        shutil.rmtree(folder)
    return target
