"""CSV files for the spreadsheet people."""
import csv
import io

from . import money


def tool_rows(store):
    return [
        {"id": t["id"], "name": t["name"], "price": money.plain(t["price"]), "shelf": t["shelf"], "notes": t["notes"]}
        for t in store.load("tools")
        if not t["retired"]
    ]


def member_rows(store):
    return [{"id": m["id"], "name": m["name"], "category": m["category"], "since": m["since"]} for m in store.load("members")]


def loan_rows(store):
    return [
        {
            "id": loan["id"],
            "tool": loan["tool"],
            "member": loan["member"],
            "start": loan["start"],
            "due": loan["due"],
            "returned": loan["returned"] or "",
            "fees": money.plain(loan["late_fee"] + loan["damage_fee"]),
        }
        for loan in store.load("loans")
    ]


ROWS = {"tools": tool_rows, "members": member_rows, "loans": loan_rows}


def to_csv(store, what):
    rows = ROWS[what](store)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0].keys()), delimiter=",", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()
