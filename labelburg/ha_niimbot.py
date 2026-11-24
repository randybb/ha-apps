"""The Niimbot printers of Home Assistant's Niimbot integration
(eigger/hass-niimbot), see ha_printers. Labelburg makes the label as for
bt://, Home Assistant prints it with niimbot.print. The models of the printers
found are added with their label sizes to the Niimbot driver. What
Labelburg needs of a model, its resolution and the dots of its printhead, is
in niimbot_models.json, made from niimprint/model.py of the integration."""

import dataclasses
import errno
import json
import logging
import os
import re
import sys

import ha_printers as ha
from app.labeldesigner import drivers, routes
from app.labeldesigner.drivers import niimbot
from app.labeldesigner.drivers.base import network_status
from app.labeldesigner.drivers.labels import FormFactor, Label

logger = logging.getLogger(__name__)

# Width x length in mm of a roll by its SKU, e.g. T12*40-155WHITE
ROLL = re.compile(r'T(\d+)\*(\d+)')
# Model: (dpi, dots of the printhead)
TABLE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'niimbot_models.json')))
# Die-cut sizes, width x length in mm, offered where the printhead is that
# wide, besides the loaded roll. ponytail: a guess at common Niimbot rolls,
# the catalogue of print.niimbot.com would know all
SIZES = niimbot.SIZES + ((20, 10), (25, 15), (30, 15), (30, 20), (40, 20), (40, 30), (40, 40), (40, 60),
                         (50, 30), (50, 40), (50, 50), (50, 70), (50, 80), (60, 40), (70, 50), (75, 50),
                         (100, 50), (100, 100), (100, 150))
# Dpi of the label sizes not made at 203
DPI: dict[str, int] = {}


def roll_size(sku: str | None) -> tuple[int, int] | None:
    """Width x length in mm of a roll by the SKU Home Assistant tells, e.g.
    T12*40-155WHITE, or the barcode of its RFID tag, e.g. 01222281."""
    roll = ROLL.match(sku or '')
    return (int(roll[1]), int(roll[2])) if roll else niimbot.ROLLS.get(sku or '')


def found() -> list[str]:
    """PRINTERS entries of the Niimbot printers of Home Assistant, their
    models added to the driver."""
    entries, models = [], {}
    for device in ha.devices('niimbot'):
        # The title is the Bluetooth name, <model>-<serial>
        bare = (device['title'] or '').rsplit('-', 1)[0]
        if bare not in TABLE:
            logger.warning('Home Assistant: the model of %s (%s) is unknown', device['name'], device['title'])
            continue
        model = f'Niimbot/{bare}'
        roll = roll_size(ha.states(f'{ha.SCHEME}{device["id"]}').get('sensor:sku'))
        models.setdefault(model, set()).update([roll] if roll else [])
        entries.append(ha.entry(device, model))
    register(models)
    return entries


def register(models: dict[str, set]):
    """Adds models, Niimbot/<model> with the rolls loaded in them, and their
    label sizes to the Niimbot driver, also where Labelburg took its models
    and label sizes from it when it was imported."""
    labels = {label.identifier: label for label in niimbot.LABELS}
    for model, rolls in models.items():
        dpi, head = TABLE[model.split('/', 1)[1]]
        per_mm = 8 if dpi == 203 else dpi / 25.4
        for width, length in dict.fromkeys(SIZES + tuple(sorted(rolls))):
            dots = (round(width * per_mm), round(length * per_mm))
            # Labels a little wider than the printhead are printed as wide
            # as it, e.g. 50 mm on the 48 mm of a B1
            if dots[0] > head + 2 * per_mm:
                continue
            across = min(dots[0], head)
            identifier = (f'niimbot{width}x{length}' + ('' if dpi == 203 else f'-{dpi}dpi')
                          + ('' if across == dots[0] else f'-{head}'))
            label = labels.get(identifier)
            labels[identifier] = (dataclasses.replace(label, models=tuple(dict.fromkeys(label.models + (model,))))
                                  if label else Label(identifier, (width, length), FormFactor.DIE_CUT, dots,
                                                      (across, dots[1]), 0, models=(model,)))
            niimbot.NAMES.setdefault(identifier, f'{width} x {length} mm die-cut (Niimbot'
                                     + ('' if dpi == 203 else f', {dpi} dpi') + ')')
            if dpi != 203:
                DPI[identifier] = dpi
    added = tuple(model for model in models if model not in niimbot.MODELS)
    old_models, old_labels = drivers.MODELS, drivers.LABELS
    niimbot.MODELS += added
    niimbot.LABELS = tuple(labels.values())
    niimbot.Niimbot.models, niimbot.Niimbot.labels = niimbot.MODELS, niimbot.LABELS
    all_models = tuple(model for driver in drivers.DRIVERS for model in driver.models)
    all_labels = tuple(label for driver in drivers.DRIVERS for label in driver.labels)
    # Every module that imported them has them
    for module in list(sys.modules.values()):
        if getattr(module, 'MODELS', None) is old_models:
            module.MODELS = all_models
        if getattr(module, 'LABELS', None) is old_labels:
            module.LABELS = all_labels
    drivers._BY_MODEL.update(dict.fromkeys(added, niimbot.DRIVER))
    drivers._BY_LABEL.update(dict.fromkeys(labels, niimbot.DRIVER))
    # Tables of the label designer made from the labels at its import
    from app.labeldesigner import label_names, tape
    label_names.SIZES.update(labels)
    for label in niimbot.LABELS:
        tape.TAKEN_BY[label.identifier] = label_names.label_printers(label)
        tape._LISTED.update(tape.TAKEN_BY[label.identifier])


def status(device: str, model: str) -> dict:
    s = ha.states(device)
    cover = s.get('binary_sensor:cover', 'unavailable')
    if cover in ('unavailable', 'unknown'):
        raise OSError(errno.EHOSTDOWN, ha.NOT_REACHED)
    state = network_status(device, model)
    state.update({'media_type': 'Die-cut labels', 'phase_type': 'Waiting to receive'})
    # As the bt:// driver tells it. The integration takes the lid of a D110_M
    # the right way round since 4.3.8 and leaves the paper unknown.
    state['errors'] = ['The cover of the printer is open'] if cover == 'on' else []
    state['status_type'] = 'Reply to status request'
    try:
        state['battery_low'] = float(s.get('sensor:battery')) <= 25
    except (TypeError, ValueError):
        pass
    # The label designer then picks the labels of the roll
    roll = roll_size(s.get('sensor:sku'))
    if roll:
        state['media_width'], state['media_length'] = roll
    return state


def send(device: str, job) -> str:
    """Each label as a niimbot.print of its own, the image as printed, across
    the printhead as wide as the label."""
    try:
        for img in job:
            ha.call('services/niimbot/print', {
                'device_id': ha.device_id(device), 'width': img.width, 'height': img.height,
                'payload': [{'type': 'dlimg', 'x': 0, 'y': 0, 'xsize': img.width, 'ysize': img.height,
                             'url': ha.png(img)}]}, timeout=120)
    except OSError as e:
        logger.warning('Printing on %s through Home Assistant failed: %s', device, e)
        return f'Home Assistant could not print the label: {e}'
    return ''


def _render(self, queue, entries, keep=None):
    job = []
    for i, entry in enumerate(entries):
        img, _ = niimbot.label_rows(entry['label'], queue.label_size)
        if keep:
            keep(img, f'niimbot_{i}')
        job.append(img)
    return job


def _fits(self, label, model):
    return label in niimbot.LABELS and model in label.models


def _label_dpi(self, label):
    return (DPI.get(label.identifier, niimbot.protocol.DPI),) * 2


niimbot.Niimbot.fits = _fits
niimbot.Niimbot.label_dpi = _label_dpi
ha.hook(niimbot.Niimbot,
        status=lambda self, device, model, *args, **kwargs: status(device, model),
        render=_render,
        send=lambda self, queue, job: send(queue.device_specifier, job))
niimbot.DRIVER.device_patterns += (ha.pattern,)
