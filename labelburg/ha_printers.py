"""Printers of Home Assistant integrations in Labelburg, as ha://<device id>:
Home Assistant reaches them, e.g. over its Bluetooth and ESPHome Bluetooth
proxies, Labelburg makes the label and hands it over. Imported before
Labelburg starts. Each integration is a module of its own, see MODULES: its
found() gives the PRINTERS entries of its printers, and it hooks ha:// into
the Labelburg driver of their model."""

import base64
import errno
import importlib
import io
import json
import logging
import os
import re
import urllib.error
import urllib.request

from app.labeldesigner import drivers

logger = logging.getLogger(__name__)

API = 'http://supervisor/core/api'
SCHEME = 'ha://'
DEVICE_ID = re.compile(r'[0-9a-f]{32}')
MODULES = ('ha_niimbot', 'ha_puqu')
# Name, title of the config entry (often the Bluetooth name, e.g.
# D110_M-G926061217) and model of each device of an integration
DEVICES = """{% set ns = namespace(found=[]) %}
{% for d in integration_entities('INTEGRATION') | map('device_id') | reject('none') | unique %}
{% set ns.found = ns.found + [{'id': d, 'name': device_attr(d, 'name_by_user') or device_attr(d, 'name'),
  'title': device_attr(d, 'config_entries') | map('config_entry_attr', 'title') | first, 'model': device_attr(d, 'model')}] %}
{% endfor %}{{ ns.found | tojson }}"""
STATES = """{% set ns = namespace(s={}) %}{% for e in device_entities('DEVICE') %}
{% set ns.s = dict(ns.s, **{e: states(e)}) %}{% endfor %}{{ ns.s | tojson }}"""
NOT_REACHED = 'Home Assistant does not reach the printer, is it on?'


def call(path: str, body: dict, timeout: float = 15) -> bytes:
    request = urllib.request.Request(
        f'{API}/{path}', method='POST', data=json.dumps(body).encode(),
        headers={'Authorization': f'Bearer {os.environ["SUPERVISOR_TOKEN"]}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as e:
        # Home Assistant tells why, e.g. that it does not reach the printer
        message = e.read().decode(errors='replace').strip() or str(e)
        if 'does not reach' in message:
            raise OSError(errno.EHOSTDOWN, NOT_REACHED) from None
        raise OSError(message) from None


def template(text: str):
    return json.loads(call('template', {'template': text}))


def devices(integration: str) -> list[dict]:
    """The devices with entities of an integration: id, name, title, model."""
    return template(DEVICES.replace('INTEGRATION', integration))


def device_id(device: str) -> str:
    found = device[len(SCHEME):]
    if not DEVICE_ID.fullmatch(found):
        raise OSError(f'{device} is no device of Home Assistant')
    return found


def states(device: str) -> dict:
    """The states of the entities of a device, by the end of their IDs,
    e.g. binary_sensor:cover for binary_sensor.kitchen_label_printer_cover."""
    found = template(STATES.replace('DEVICE', device_id(device)))
    return {entity.split('.', 1)[0] + ':' + entity.rsplit('_', 1)[-1]: state for entity, state in found.items()}


def png(img) -> str:
    out = io.BytesIO()
    img.save(out, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(out.getvalue()).decode()


def name(device: dict) -> str:
    """The name of a device as a PRINTERS name."""
    return re.sub(r'[^\w .-]', ' ', device['name'] or '').strip()[:40].strip(' ._-')


def entry(device: dict, model: str) -> str:
    shown = name(device)
    return f'{shown}:{model}={SCHEME}{device["id"]}' if shown else f'{model}={SCHEME}{device["id"]}'


def hook(driver_class, **methods):
    """Methods of a driver class that take ha:// besides its own devices:
    each given one gets (self, device or queue, ...) for ha://, the driver's
    own one the rest. Which argument holds the device is told by the name:
    status and _status take the device, render and send the queue."""
    for method, replacement in methods.items():
        own = getattr(driver_class, method)

        def patched(self, first, *args, _own=own, _replacement=replacement, **kwargs):
            device = getattr(first, 'device_specifier', first)
            return (_replacement if device.startswith(SCHEME) else _own)(self, first, *args, **kwargs)
        setattr(driver_class, method, patched)


pattern = re.compile(re.escape(SCHEME) + DEVICE_ID.pattern)
drivers.DEVICE_PATTERNS += (pattern,)

if os.environ.get('SUPERVISOR_TOKEN'):
    # ponytail: looked for once at the start, restart the app for a new printer
    added = []
    for module_name in MODULES:
        try:
            added += importlib.import_module(module_name).found()
        except (OSError, ValueError) as e:
            logging.getLogger('gunicorn.error').warning('Home Assistant: no printers of %s, %s', module_name, e)
    if added:
        # PRINTERS replaces PRINTER_PRINTER, the configured printer stays first
        if not os.environ.get('PRINTERS') and os.environ.get('PRINTER_PRINTER') and os.environ.get('PRINTER_MODEL'):
            os.environ['PRINTERS'] = f'{os.environ["PRINTER_MODEL"]}={os.environ["PRINTER_PRINTER"]}'
        os.environ['PRINTERS'] = ','.join(filter(None, [os.environ.get('PRINTERS', ''), *added]))
        print(f'Printers of Home Assistant: {", ".join(added)}', flush=True)
else:
    for module_name in MODULES:
        importlib.import_module(module_name)
