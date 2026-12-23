"""Search in names and notes."""
from . import table, tools


def words(text):
    return [word.strip(".,()") for word in text.lower().split()]


def score(tool, wanted):
    """Names count more than notes. 0 means no match."""
    points = 0
    for word in wanted:
        in_name = any(part.startswith(word) for part in words(tool["name"]))
        in_notes = any(part.startswith(word) for part in words(tool["notes"]))
        if not in_name and not in_notes:
            return 0
        points += 3 if in_name else 1
    return points


def find(store, query):
    wanted = query.split()
    found = [(score(tool, wanted), tool) for tool in tools.active(store)]
    found = [(points, tool) for points, tool in found if points]
    found.sort(key=lambda pair: (-pair[0], pair[1]["name"]))
    return [tool for _, tool in found]


def listing(store, query):
    found = find(store, query)
    if not found:
        return f"nothing found for {query}"
    return table.render(["id", "name", "shelf"], [[t["id"], t["name"], t["shelf"]] for t in found])
