"""Labelburg below the path of Home Assistant's ingress, e.g.
/api/hassio_ingress/<token>, which its proxy tells in X-Ingress-Path.
Opened on its own port it stays at /."""

# The Niimbot printers of Home Assistant first, they go to PRINTERS
import ha_printers  # noqa: F401
from wsgi import app as labelburg

# The ingress proxy of the Supervisor, only it may move Labelburg below a path
INGRESS_PROXY = '172.30.32.2'


def app(environ, start_response):
    path = environ.get('HTTP_X_INGRESS_PATH', '')
    if path and environ.get('REMOTE_ADDR') == INGRESS_PROXY:
        environ['SCRIPT_NAME'] = path.rstrip('/')
    return labelburg(environ, start_response)
