# can2mqtt

[can2mqtt](https://github.com/mrk-its/can2mqtt) of mrk-its 0.2.13 with these changes:

- With `interface: socketcan` the app sets the bitrate of `channel` and brings it up
  before can2mqtt starts. python-can doesn't configure socketcan interfaces, so without
  that a USB adapter like a candleLight/gs_usb one stays down after every reboot or
  replug.
- The MQTT broker is set by `mqtt_host`, `mqtt_port`, `mqtt_username` and
  `mqtt_password` instead of one `mqtt_server` URL, and the password stays out of the
  log: the command line is logged with `***`.

can2mqtt exits when the adapter goes away (replug, USB re-enumeration), the app then
waits for the channel, brings it up again and restarts can2mqtt after 5 s.

can2mqtt takes the credentials inside an `mqtt://` URL, so the user name can't contain
`:` and neither of them `/`, `?` or `#`.

`remote_log_level` sets which log lines can2mqtt reads from the nodes (`NONE` by
default, `AUTO` takes each node's own level); in Home Assistant every node with remote
logs also has a **Remote log level** select.

`state_refresh_interval` re-reads all entity states about every that many seconds, one
node at a time, so Home Assistant catches up with CAN messages that were lost (300 by
default, 0 turns it off).
