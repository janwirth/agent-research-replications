# Commands

Start every command with `python -m shed`. Put `--today 2026-03-03` before the command to work as if it were that day.

## Tools

- `tool list` shows all tools. Retired tools are left out, `--all` shows them too.
- `tool show T001` shows one tool with its loans.
- `tool find ladder` searches names and notes.
- `tool add "Belt sander" --price 89.00 --shelf B2` adds a tool.
- `tool retire T001` takes a tool out of the shed for good.

## Members

- `member list` shows all members.
- `member show M001` shows one member and what is out.
- `member add "Ida Holm" --category basic` adds a member. The categories are basic, plus and junior.
- `member block M001` stops a member from borrowing.

## Loans

- `loan out T001 M001` lends a tool.
- `loan back L0001` takes a tool back. Add `--damaged` when it is broken.
- `loan renew L0001` gives more time.
- `loan list` shows open loans, the one that is due first on top.
- `overdue` shows loans that are late.
- `fee L0001` shows what a loan costs today.
- `remind` prints the reminders of today.

## Reservations

- `reserve add T001 M001 2026-03-10` keeps a tool for a member.
- `reserve list` shows the reservations.

## Repairs

- `repair add T001 "new cable" --cost 12.50` opens a repair.
- `repair done R001` closes it.
- `repair list` shows open repairs.

## Lists and numbers

- `report inventory` counts tools for each shelf.
- `report month 2026-02` sums up one month.
- `report top --n 5` shows the tools that go out most.
- `report money` shows the income of each month.
- `stats` prints a few numbers about the shed.
- `export tools` prints a CSV file. Also `export members` and `export loans`.
- `import tools new.csv` reads tools from a CSV file with name, price, shelf and notes.
- `label T001` prints a label for a tool.

## Care

- `check` looks for mistakes in the data.
- `backup` copies the data files and removes old copies.
