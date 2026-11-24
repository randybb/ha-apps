"""The PUQU printers (Q00, Reekon P1L) of the PUQU integration of Home
Assistant (randybb/ha-puqu), see ha_printers. Labelburg makes the rows of the
label as for bt://, Home Assistant prints them as an image with puqu.print and
asks the state with puqu.status."""

import errno
import json
import logging

from PIL import Image

import ha_printers as ha
from app.labeldesigner.drivers import puqu
from app.labeldesigner.drivers.base import network_status

logger = logging.getLogger(__name__)
MODEL = puqu.MODELS[0]


def found() -> list[str]:
    return [ha.entry(device, MODEL) for device in ha.devices('puqu')]


def status(device: str, model: str) -> dict:
    # Heard over Bluetooth: else the printer is not connected to at all
    if ha.states(device).get('binary_sensor:connectivity') != 'on':
        raise OSError(errno.EHOSTDOWN, ha.NOT_REACHED)
    answer = json.loads(ha.call('services/puqu/status?return_response', {'device_id': ha.device_id(device)}, timeout=40))
    told = answer.get('service_response', answer)
    state = network_status(device, model)
    state.update({'media_type': 'Die-cut labels', 'phase_type': 'Waiting to receive', 'errors': told['errors'],
                  'status_type': 'Error occurred' if told['errors'] else 'Reply to status request'})
    if told.get('low_battery'):
        state['battery_low'] = True
    return state


def image(rows: list[list[int]]) -> Image.Image:
    """Rows of dots, 1 printed, as an image: printed dots black."""
    img = Image.new('1', (len(rows[0]), len(rows)), 1)
    img.putdata([0 if dot else 1 for row in rows for dot in row])
    return img


def send(device: str, job) -> str:
    """Each label as a puqu.print of its own."""
    try:
        for rows in job:
            ha.call('services/puqu/print', {'device_id': ha.device_id(device), 'image': ha.png(image(rows))},
                    timeout=120)
    except OSError as e:
        logger.warning('Printing on %s through Home Assistant failed: %s', device, e)
        return f'Home Assistant could not print the label: {e}'
    return ''


# _status: status() around it leaves a printer that is off alone for a while
ha.hook(puqu.Puqu,
        _status=lambda self, device, model: status(device, model),
        send=lambda self, queue, job: send(queue.device_specifier, job))
puqu.DRIVER.device_patterns += (ha.pattern,)
