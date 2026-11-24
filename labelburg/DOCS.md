# Labelburg

[Labelburg](https://github.com/DL6ER/labelburg) designs and prints labels on
Brother QL and P-touch, Niimbot, PUQU, ESC/POS and ZPL printers. The app runs
its published image, opens in the sidebar and keeps the saved labels in its
data, which is part of the backups.

## Options

| Option | Environment variable of Labelburg |
|---|---|
| `printers` | `PRINTERS`, e.g. `QL-700=usb://0x04f9:0x2042,Epson/ESC-POS=usbip://printserver.local/1-1.3` |
| `printer_model`, `printer_printer` | `PRINTER_MODEL`, `PRINTER_PRINTER` for a single printer |
| `label_default_size` | `LABEL_DEFAULT_SIZE` |
| `webhook_password` | `WEBHOOK_PASSWORD` |
| `hosts` | `HOSTS`, host names besides those of the home network, e.g. `labels.example.com` or `.example.com` |
| `log_level` | `LOG_LEVEL` |

See the [Labelburg README](https://github.com/DL6ER/labelburg#settings).

## Printers of Home Assistant

Printers of the [Niimbot](https://github.com/eigger/hass-niimbot) and
[PUQU](https://github.com/randybb/ha-puqu) integrations are found at the start
and added to `printers` as `ha://<device id>`: Labelburg makes the label, Home
Assistant prints it, also through its Bluetooth proxies. Restart the app for a
printer added later.

## MCP

The app offers its MCP endpoint `/mcp` to Home Assistant, with a token made on
the first start.
