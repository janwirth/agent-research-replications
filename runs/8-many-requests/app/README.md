# Tool shed

A small command line program for a tool library. Members borrow drills, ladders and saws, and bring them back.

- [Install](docs/install.md): needs Python 3.8 or newer, nothing else
- [Commands](docs/commands.md)
- [How the shed works](docs/rules.md)
- [Data files](docs/data.md)

Try it:

```
python -m shed tool list
python -m shed --today 2026-03-03 overdue
```

Run the tests with `python -m unittest`.
