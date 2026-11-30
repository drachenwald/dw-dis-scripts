FROM python:3.13-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DIS_DATA_DIR=/srv/dis/data \
    GOOGLE_DIS_FILE=/run/secrets/google_dis.json

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py google_sheets_to_json.py google_sheets.json \
     fetch_rss.py thisisdrachenwald_feedlist.json ./

# Fixed uid/gid shared with slurp so both can write to the shared dis-data volume.
RUN groupadd -g 10001 dis && useradd -M -u 10001 -g dis dis \
 && mkdir -p /srv/dis/data && chown -R dis:dis /srv/dis /app
USER dis

# One run per container start; scheduled by cron on the host (dw-docker/bin/job.sh).
CMD ["python", "google_sheets_to_json.py"]
