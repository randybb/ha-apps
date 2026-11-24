"""Tells Home Assistant about the MCP endpoint of Labelburg, as the ESPHome
app does for its Device Builder: its Model Context Protocol integration then
offers it. Only once /mcp answers, i.e. where the image has it. The token of
/data/mcp_token goes with it, Home Assistant 2026.12 and newer send it as a
bearer token."""

import json
import os
import time
import urllib.error
import urllib.request

PORT = 8013
URL = f'http://127.0.0.1:{PORT}/mcp'


def mcp_status() -> int:
    """The status /mcp answers a GET with, 404 where there is none."""
    try:
        with urllib.request.urlopen(URL, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError:
        return 0


def main():
    # Labelburg starts in a few seconds, give it two minutes
    for _ in range(60):
        status = mcp_status()
        if status:
            break
        time.sleep(2)
    if status in (0, 404):
        print('discovery: no MCP endpoint, nothing to tell Home Assistant', flush=True)
        return
    config = {'url': URL}
    token = os.environ.get('MCP_TOKEN')
    if token:
        config['token'] = token
    request = urllib.request.Request(
        'http://supervisor/discovery', method='POST',
        data=json.dumps({'service': 'mcp', 'config': config}).encode(),
        headers={'Authorization': f'Bearer {os.environ["SUPERVISOR_TOKEN"]}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=10):
            print('discovery: the MCP endpoint told to Home Assistant', flush=True)
    except OSError as e:
        print(f'discovery: Home Assistant could not be told about the MCP endpoint: {e}', flush=True)


if __name__ == '__main__':
    main()
