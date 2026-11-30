ARG BUILD_ARCH
FROM mrkits/image-${BUILD_ARCH}-can2mqtt:0.2.9
# busybox ip can't configure CAN interfaces
RUN apk add --no-cache iproute2
# can2mqtt 0.2.9 logs the MQTT password at start, keep only host and port
RUN f=/root/.local/lib/python3.12/site-packages/can2mqtt/can2mqtt.py \
 && sed -i 's/logger.info("server: %s, extra_auth: %s", mqtt_server, extra_auth)/logger.info("server: %s:%s", mqtt_server, extra_auth.get("port", 1883))/' "$f" \
 && grep -q 'logger.info("server: %s:%s"' "$f"
COPY run.sh /app/run.sh
RUN chmod a+x /app/run.sh
