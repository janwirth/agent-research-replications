#!/bin/sh
# Runs one of the scripts without network and without a login: SQLGLOT_DIR=clone docker.sh script.py [folder with sessions]
here=$(cd "$(dirname "$0")" && pwd)
exec docker run --rm --network none --cpus 6 --memory 10g -e PYTHONDONTWRITEBYTECODE=1 -e SQLGLOT_DIR=/p -v "$here":/x:ro -v "$SQLGLOT_DIR":/p:ro ${2:+-v "$2":/out:ro} -w /x --entrypoint python3 agent-rig-sqlglot:1 "/x/$1"
