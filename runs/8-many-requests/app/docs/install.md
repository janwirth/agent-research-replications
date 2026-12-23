# Install

1. Get Python 3.8 or newer. Check it with `python --version`.
2. Copy this folder to the computer at the desk.
3. Run `python -m shed check`. It reads all data files and lists problems.

There is nothing to compile and there are no packages to add. The program reads `shed.toml`, and that needs the
`tomllib` module of Python. On a computer with Python 3.8 the desk can use the same folder.

## Move to another computer

Copy the whole folder. The data is in `data/`, the backups are in `data/backup/`.
