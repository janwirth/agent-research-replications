FROM python:3.13-slim AS p
RUN pip install --no-cache-dir --target /py duckdb pytz python-dateutil numpy pandas setuptools
FROM agent-rig:1
COPY --from=p /py /usr/local/lib/python3.13/dist-packages
RUN ln -s /usr/bin/python3 /usr/local/bin/python
