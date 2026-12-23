"""The command line."""
import argparse
import sys
from datetime import date

from . import backup, checks, config, dates, export, fees, importer, labels, loans, members, money, notify, overdue
from . import repairs, reports, reservations, search, stats, tools
from .errors import ShedError
from .store import Store


def build_parser():
    parser = argparse.ArgumentParser(prog="shed", description="Lend tools to members.")
    parser.add_argument("--today", help="work as if it were this day, for example 2026-03-03")
    parser.add_argument("--data", default="data", help="folder with the data files")
    commands = parser.add_subparsers(dest="command", required=True)

    tool = commands.add_parser("tool", help="the tools").add_subparsers(dest="action", required=True)
    p = tool.add_parser("list")
    p.add_argument("--all", action="store_true", help="retired tools too")
    p = tool.add_parser("show")
    p.add_argument("id")
    p = tool.add_parser("find")
    p.add_argument("query")
    p = tool.add_parser("add")
    p.add_argument("name")
    p.add_argument("--price", required=True)
    p.add_argument("--shelf", required=True)
    p.add_argument("--notes", default="")
    p.add_argument("--dangerous", action="store_true")
    p = tool.add_parser("retire")
    p.add_argument("id")

    member = commands.add_parser("member", help="the members").add_subparsers(dest="action", required=True)
    member.add_parser("list")
    p = member.add_parser("show")
    p.add_argument("id")
    p = member.add_parser("add")
    p.add_argument("name")
    p.add_argument("--category", default="basic")
    p = member.add_parser("block")
    p.add_argument("id")

    loan = commands.add_parser("loan", help="lend and take back").add_subparsers(dest="action", required=True)
    p = loan.add_parser("out")
    p.add_argument("tool")
    p.add_argument("member")
    p = loan.add_parser("back")
    p.add_argument("id")
    p.add_argument("--damaged", action="store_true")
    p = loan.add_parser("renew")
    p.add_argument("id")
    loan.add_parser("list")

    commands.add_parser("overdue", help="loans that are late")
    p = commands.add_parser("fee", help="what a loan costs today")
    p.add_argument("id")
    commands.add_parser("remind", help="print the reminders of today")

    reserve = commands.add_parser("reserve", help="keep a tool for a member").add_subparsers(dest="action", required=True)
    p = reserve.add_parser("add")
    p.add_argument("tool")
    p.add_argument("member")
    p.add_argument("day")
    p = reserve.add_parser("cancel")
    p.add_argument("id")
    reserve.add_parser("list")

    repair = commands.add_parser("repair", help="broken tools").add_subparsers(dest="action", required=True)
    p = repair.add_parser("add")
    p.add_argument("tool")
    p.add_argument("what")
    p.add_argument("--cost", default="0")
    p = repair.add_parser("done")
    p.add_argument("id")
    repair.add_parser("list")

    report = commands.add_parser("report", help="lists and sums").add_subparsers(dest="action", required=True)
    report.add_parser("inventory")
    p = report.add_parser("month")
    p.add_argument("month")
    p = report.add_parser("top")
    p.add_argument("--n", type=int, default=5)
    report.add_parser("money")

    commands.add_parser("stats", help="a few numbers")
    p = commands.add_parser("export", help="print a CSV file")
    p.add_argument("what", choices=sorted(export.ROWS))
    p = commands.add_parser("import", help="read a CSV file")
    p.add_argument("what", choices=["tools"])
    p.add_argument("file")
    p = commands.add_parser("label", help="a label for a tool")
    p.add_argument("id")
    commands.add_parser("check", help="look for mistakes in the data")
    commands.add_parser("backup", help="copy the data files")
    return parser


def run_tool(args, store, today, settings):
    if args.action == "list":
        return tools.listing(store, args.all)
    if args.action == "show":
        return tools.details(store, args.id)
    if args.action == "find":
        return search.listing(store, args.query)
    if args.action == "add":
        tool = tools.add(store, today, args.name, money.read(args.price), args.shelf, args.notes, args.dangerous)
        return f"added {tool['id']} {tool['name']}"
    tool = tools.retire(store, today, args.id)
    return f"retired {tool['id']} {tool['name']}"


def run_member(args, store, today, settings):
    if args.action == "list":
        return members.listing(store)
    if args.action == "show":
        return members.details(store, args.id)
    if args.action == "add":
        member = members.add(store, today, args.name, args.category)
        return f"added {member['id']} {member['name']}"
    member = members.block(store, today, args.id)
    return f"blocked {member['id']} {member['name']}"


def run_loan(args, store, today, settings):
    if args.action == "out":
        loan, deposit = loans.checkout(store, today, args.tool, args.member, settings)
        return f"{loan['id']} due {loan['due']}\ndeposit {money.show(deposit)}"
    if args.action == "back":
        loan = loans.take_back(store, today, args.id, settings, args.damaged)
        return f"{loan['id']} is back\nto pay {money.show(loan['late_fee'] + loan['damage_fee'])}"
    if args.action == "renew":
        loan = loans.renew(store, today, args.id, settings)
        return f"{loan['id']} due {loan['due']}"
    return loans.listing(store)


def run_reserve(args, store, today, settings):
    if args.action == "add":
        entry = reservations.add(store, today, args.tool, args.member, dates.parse(args.day), settings)
        return f"{entry['id']} {entry['tool']} is kept for {entry['member']} on {entry['day']}"
    if args.action == "cancel":
        reservations.cancel(store, today, args.id)
        return f"cancelled {args.id}"
    return reservations.listing(store)


def run_repair(args, store, today, settings):
    if args.action == "add":
        entry = repairs.add(store, today, args.tool, args.what, money.read(args.cost))
        return f"opened {entry['id']} for {entry['tool']}"
    if args.action == "done":
        return f"closed {repairs.done(store, today, args.id)['id']}"
    return repairs.listing(store)


def run_report(args, store, today, settings):
    if args.action == "inventory":
        return reports.inventory(store)
    if args.action == "month":
        return reports.month(store, args.month)
    if args.action == "top":
        return reports.top(store, args.n)
    return reports.income(store)


def run_import(args, store, today, settings):
    added = importer.import_tools(store, today, args.file)
    return f"added {len(added)} tools" if added else "nothing to import"


def run_label(args, store, today, settings):
    return labels.make_label(tools.get(store, args.id), settings)


COMMANDS = {
    "tool": run_tool,
    "member": run_member,
    "loan": run_loan,
    "reserve": run_reserve,
    "repair": run_repair,
    "report": run_report,
    "import": run_import,
    "label": run_label,
    "overdue": lambda args, store, today, settings: overdue.listing(store, today),
    "fee": lambda args, store, today, settings: fees.describe(store, loans.get(store, args.id), today, settings),
    "remind": lambda args, store, today, settings: notify.reminders(store, today, settings),
    "stats": lambda args, store, today, settings: stats.summary(store),
    "export": lambda args, store, today, settings: export.to_csv(store, args.what).rstrip("\n"),
    "check": lambda args, store, today, settings: checks.listing(store),
    "backup": lambda args, store, today, settings: f"copied to {backup.make(store, today, settings)}",
}


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        today = dates.parse(args.today) if args.today else date.today()
        print(COMMANDS[args.command](args, Store(args.data), today, config.load()))
    except ShedError as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    return 0
