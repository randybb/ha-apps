"""Runs in the built Labelburg app image: the Home Assistant modules hook into
the Labelburg of the image and the label designer answers, with printers of a
fake Home Assistant. Catches Labelburg updates that break the hooks."""
import os
import sys

sys.path.insert(0, '/app')
os.chdir('/app')
import ha_printers as ha  # noqa: E402

FAKE = {
    'niimbot': [{'id': 'a' * 32, 'name': 'Kitchen', 'title': 'D110_M-G1', 'model': 'D110_M'},
                {'id': 'b' * 32, 'name': 'Other', 'title': 'B21-X', 'model': 'B21'}],
    'puqu': [{'id': 'c' * 32, 'name': 'P1L', 'title': 'P1L-1', 'model': 'P1L'}],
}
ha.devices = lambda integration: FAKE.get(integration, [])
ha.states = lambda device: {'sensor:sku': 'T12*40-155WHITE', 'binary_sensor:cover': 'off'}

import ha_niimbot  # noqa: E402
import ha_puqu  # noqa: E402

entries = ha_niimbot.found() + ha_puqu.found()
assert len(entries) == 3, entries
os.environ['PRINTERS'] = 'QL-700=usb://0x04f9:0x2042,' + ','.join(entries)

from wsgi import app  # noqa: E402
from app.labeldesigner import drivers  # noqa: E402

assert 'Niimbot/B21' in drivers.MODELS
client = app.test_client()
assert client.get('/labeldesigner/', headers={'Host': 'localhost'}).status_code == 200
status = client.get('/labeldesigner/api/printer_status?printer=' + 'ha://' + 'a' * 32, headers={'Host': 'localhost'})
assert status.status_code == 200, status.data
print('ok')
