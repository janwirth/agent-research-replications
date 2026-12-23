# Data files

All files are JSON lists in `data/`. The program writes them again after each change.

| File | One entry |
| --- | --- |
| `tools.json` | id, name, price in cents, shelf, notes, dangerous, retired |
| `members.json` | id, name, category (basic, plus or junior), since, blocked |
| `loans.json` | id, tool, member, start, due, returned, renewals, late_fee, damage_fee |
| `reservations.json` | id, tool, member, day |
| `repairs.json` | id, tool, what, cost, opened, closed |

Every change is also written as a line to `data/journal.log`.
