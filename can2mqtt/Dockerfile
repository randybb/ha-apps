ARG BUILD_ARCH
FROM mrkits/image-${BUILD_ARCH}-can2mqtt:0.2.13-b10
# busybox ip can't configure CAN interfaces
RUN apk add --no-cache iproute2
COPY run.sh /app/run.sh
RUN chmod a+x /app/run.sh
