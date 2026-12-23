#!/bin/sh
# Runs one of the scripts without network and without a login: docker.sh script.py [folder with sessions]
here=$(cd "$(dirname "$0")" && pwd)
exec docker run --rm --network none --cpus 5 --memory 6g -e PYTHONDONTWRITEBYTECODE=1 -v "$here":/x:ro ${2:+-v "$2":/out} -w /x --entrypoint python3 agent-rig:1 "/x/$1"
