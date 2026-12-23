"""One line for every change, so that the desk can see what happened."""


def write(store, today, what, *ids):
    line = f"{today.isoformat()} {what} {' '.join(ids)}\n"
    with (store.folder / "journal.log").open("a", encoding="utf-8") as f:
        f.write(line)
