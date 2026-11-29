FROM python:3.13-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY slurp.py .

# Fixed uid/gid shared with the dw-dis-scripts image so both can write to the shared dis-data volume.
RUN addgroup -g 10001 dis && adduser -D -H -u 10001 -G dis dis \
 && mkdir -p /srv/dis/data && chown -R dis:dis /srv/dis
USER dis

EXPOSE 8000
CMD ["python", "slurp.py"]
