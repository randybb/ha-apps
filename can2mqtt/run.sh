#!/usr/bin/with-contenv bashio
# run.sh of mrk-its/can2mqtt 0.2.9, plus:
# - brings the socketcan channel up, python-can doesn't configure socketcan
# - MQTT host, port, user and password as separate options, the password
#   stays out of the log
INTERFACE=$(bashio::config 'interface')
CHANNEL=$(bashio::config 'channel')
BITRATE=$(bashio::config 'bitrate')
MQTT_HOST=$(bashio::config 'mqtt_host')
MQTT_PORT=$(bashio::config 'mqtt_port' 1883)
MQTT_USERNAME=$(bashio::config 'mqtt_username' '')
MQTT_PASSWORD=$(bashio::config 'mqtt_password' '')
TOPIC=$(bashio::config 'mqtt_topic_prefix')
TOPIC=$(test -n "$TOPIC" && echo "-t $TOPIC")
TIMEOUT=$(bashio::config 'sdo_response_timeout' 2.0)
FIRMWARE_DIR=$(bashio::config 'firmware_dir')
EXTRA_ARGS=$(bashio::config 'extra_args')
if test "$EXTRA_ARGS" == null; then
  EXTRA_ARGS=''
fi

test "$MQTT_USERNAME" == null && MQTT_USERNAME=''
test "$MQTT_PASSWORD" == null && MQTT_PASSWORD=''
# can2mqtt takes the user and password only inside an mqtt:// URL
if test -n "$MQTT_USERNAME"; then
  AUTH="${MQTT_USERNAME}:${MQTT_PASSWORD}@"
  AUTH_LOG="${MQTT_USERNAME}:***@"
fi
SERVER="mqtt://${AUTH}${MQTT_HOST}:${MQTT_PORT}"

if test "$INTERFACE" == socketcan && test -n "$CHANNEL" && test "$CHANNEL" != null; then
  ip link set "$CHANNEL" down
  ip link set "$CHANNEL" type can bitrate "$BITRATE" || bashio::log.warning "cannot set bitrate on $CHANNEL"
  ip link set "$CHANNEL" up || bashio::log.warning "cannot bring $CHANNEL up"
fi

bashio::log.info "can2mqtt -i $INTERFACE -s mqtt://${AUTH_LOG}${MQTT_HOST}:${MQTT_PORT} -c $CHANNEL -b $BITRATE $TOPIC --sdo-response-timeout $TIMEOUT --firmware-dir $FIRMWARE_DIR $EXTRA_ARGS"
exec can2mqtt -i "$INTERFACE" -s "$SERVER" -c "$CHANNEL" -b "$BITRATE" $TOPIC --sdo-response-timeout $TIMEOUT --firmware-dir $FIRMWARE_DIR $EXTRA_ARGS
