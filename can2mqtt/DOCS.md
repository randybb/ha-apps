# can2mqtt

[can2mqtt](https://github.com/mrk-its/can2mqtt) of mrk-its 0.2.9 with these changes:

- With `interface: socketcan` the app sets the bitrate of `channel` and brings it up
  before can2mqtt starts. python-can doesn't configure socketcan interfaces, so without
  that a USB adapter like a candleLight/gs_usb one stays down after every reboot or
  replug.
- The MQTT broker is set by `mqtt_host`, `mqtt_port`, `mqtt_username` and
  `mqtt_password` instead of one `mqtt_server` URL, and the password stays out of the
  log: the command line is logged with `***` and can2mqtt logs only the host and port.

The channel comes up only when the app starts: unplug the adapter while it runs and
can2mqtt exits with "Network is down", the next start brings the channel up again.

can2mqtt takes the credentials inside an `mqtt://` URL, so the user name can't contain
`:` and neither of them `/`, `?` or `#`.
