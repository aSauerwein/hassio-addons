FROM python:3.13-slim-trixie
WORKDIR /app
COPY fetch.py .
RUN python fetch.py && pip install --no-cache-dir -r requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends ghostscript cups cups-filters printer-driver-hpcups sane-utils libsane-hpaio \
    && rm -rf /var/lib/apt/lists/* \
    && /usr/lib/cups/daemon/cups-driverd cat drv:///hpcups.drv/hp-laserjet_pro_mfp_m127fn.ppd > m127fn.ppd \
    && grep -q hpcups m127fn.ppd \
    && mkdir -p /usr/share/hplip/scan/plugins /usr/share/hplip/prnt/plugins /var/lib/hp \
    && ln -sf /tmp/hp/bb_soapht.so /usr/share/hplip/scan/plugins/bb_soapht.so \
    && ln -sf /tmp/hp/hbpl1.so /usr/share/hplip/prnt/plugins/hbpl1.so \
    && ln -sf /tmp/hp/hplip.state /var/lib/hp/hplip.state
COPY run.py gateway.py ./
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1
CMD ["python", "run.py"]
