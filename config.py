"""
Configuration for the DIS scripts.

Paths are the paths *inside the container*. /srv/dis/data is the shared
`dis-data` volume: the dis-web nginx container serves it read-only at
https://dis.drachenwald.org/data/ and slurp writes to it too.

Every value can be overridden with an environment variable of the same name.

Secrets are NOT stored here. The Google service account key (GOOGLE_DIS) is
read from a JSON file mounted into the container at runtime, by default as
the compose secret /run/secrets/google_dis.json.
"""
import json
import os

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get('DIS_DATA_DIR', '/srv/dis/data')

THISIS_JSON = os.environ.get('THISIS_JSON', os.path.join(DATA_DIR, 'thisisdrachenwald.json'))
THISIS_RSS = os.environ.get('THISIS_RSS', os.path.join(DATA_DIR, 'thisisdrachenwald.rss'))
FEEDLIST_YAML = os.environ.get('FEEDLIST_YAML', os.path.join(DATA_DIR, 'thisisdrachenwald_feedlist.yaml'))
FEEDLIST_JSON = os.environ.get('FEEDLIST_JSON', os.path.join(APP_DIR, 'thisisdrachenwald_feedlist.json'))
# copy of the feed list in the served folder; the drachenwald site downloads it from DIS
FEEDLIST_PUBLIC_JSON = os.environ.get('FEEDLIST_PUBLIC_JSON', os.path.join(DATA_DIR, 'thisisdrachenwald_feedlist.json'))

ARMORIAL_PATH = os.environ.get('ARMORIAL_PATH', os.path.join(DATA_DIR, 'arms'))
NEWSLETTERS_PATH = os.environ.get('NEWSLETTERS_PATH', os.path.join(DATA_DIR, 'newsletters.json'))

# List of sheets to fetch; baked into the image. Its "dest" paths are container paths.
SHEETS_LIST = os.environ.get('SHEETS_LIST', os.path.join(APP_DIR, 'google_sheets.json'))

# Google service account key - mounted at runtime, never in git or the image.
GOOGLE_DIS_FILE = os.environ.get('GOOGLE_DIS_FILE', '/run/secrets/google_dis.json')


def load_google_dis():
    with open(GOOGLE_DIS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)
