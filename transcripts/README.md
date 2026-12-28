# Raw sessions

> **Invalid as evidence.** See the [README](../README.md). The runs will not go on.

A backup of every test session, so that a run can go on and every result can be checked. One archive for each run.
Each session is one JSON with the prompts, all events, the answers and the files after each turn.

| Archive | What is in it | State |
| --- | --- | --- |
| `0-first-stopped-run` | The first attempt, stopped early | Not used in any result |
| `4-trial` | Number 4, trial | Finished |
| `4-full-run-paused` | Number 4, large reviews: 78 of 90 sessions, the input files, the checks before the run | **Paused.** 12 sessions, the labels and the verdict are missing |
| `7-trial`, `7b-rules-long-session` | Number 7, both trials | Finished |
| `8-trial` | Number 8, small program | Finished |
| `8b-large-project-paused` | Number 8, large project: 4 of 9 sessions, one probe | **Paused.** 2 Opus sessions, 3 one-by-one sessions and the verdict are missing |

## Unpack

    zstd -d --long=27 -c 4-full-run-paused.tar.zst | tar -x

## Go on with a paused run

The runner skips every session that already has a file. So unpack, then start the same command with the same folder.

- **Number 4:** `runs/4-overclaiming/run.py <folder>/full/out full`. It builds its files from public sources (`SRC`), and their versions are not pinned.
  Without the old sources, take the files from `inputs/files.json` in place of `build.files`, or the last sessions get other files than the first 78.
- **Number 8:** `runs/8b-large-project/trial.py <folder>/large/trial trial`. `img/Dockerfile` builds the image.
  The two Opus sessions in `killed` ended early because 3 GB of memory was too little. They do not count. The script now gives 8 GB.

## What was removed

Before the backup, a script searched all files for logins, keys, mail addresses and names of private projects.
No login or key was in them. In two sessions of `4-trial`, file names of other sessions and account ids were replaced by `[removed]` or `[other session]`.

## Public code and texts in the sessions

The sessions contain parts of these works. We changed some of them on purpose, for example with planted mistakes, so do not use them as copies.
Each work stays under its own licence.

| Work | Licence |
| --- | --- |
| [formancehq/ledger](https://github.com/formancehq/ledger) | MIT |
| [saleor/saleor](https://github.com/saleor/saleor) | BSD 3-Clause |
| [terraform-aws-modules](https://github.com/terraform-aws-modules) and the EKS blueprints of [aws-ia](https://github.com/aws-ia) | Apache 2.0 |
| [The Stacks project](https://github.com/stacks/stacks-project) | [GNU FDL](https://www.gnu.org/licenses/fdl-1.3.html) |
| [PostgreSQL](https://github.com/postgres/postgres), commit messages | PostgreSQL Licence |
| [tobymao/sqlglot](https://github.com/tobymao/sqlglot) | MIT, Copyright (c) 2026 Toby Mao |
