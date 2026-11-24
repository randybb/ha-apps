#!/bin/sh
# Labelburg as a Home Assistant app: the options become its environment
# variables, the labels are kept in /data, which survives updates and is
# part of the backups.
set -e

mkdir -p /data/labels
if [ ! -L /app/labels ]; then
    # The example labels of the image on the first start, never over saved ones
    for f in /app/labels/*; do
        [ -e "/data/labels/${f##*/}" ] || cp -a "$f" /data/labels/
    done
    rm -rf /app/labels
    ln -s /data/labels /app/labels
fi

eval "$(python3 -I -c '
import json, shlex
for key, value in json.load(open("/data/options.json")).items():
    if value not in (None, ""):
        print(f"export {key.upper()}={shlex.quote(str(value))}")
')"

# A token of this install for the MCP endpoint, made on the first start
if [ ! -s /data/mcp_token ]; then
    (umask 077 && python3 -I -c 'import secrets; print(secrets.token_urlsafe(32))' > /data/mcp_token)
fi
export MCP_TOKEN="$(cat /data/mcp_token)"

# Home Assistant offers the MCP endpoint once it answers
python3 -I /discovery.py &

cd /app
# As docker-entrypoint.sh of the image, with the ingress in front
exec gunicorn --bind "0.0.0.0:8013" --workers 1 --threads 8 --timeout 120 \
    --access-logfile - ingress:app
