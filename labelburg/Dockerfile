FROM ghcr.io/dl6er/labelburg:11.1.0
COPY run.sh /run.sh
COPY ingress.py ha_printers.py ha_niimbot.py ha_puqu.py niimbot_models.json /app/
COPY discovery.py /discovery.py
ENTRYPOINT ["sh", "/run.sh"]
