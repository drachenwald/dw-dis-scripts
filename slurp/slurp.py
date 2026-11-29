"""
slurp - a tiny upload endpoint for DIS (Drachenwald Information Services).

Accepts one URL:  POST /slurp?to=<destination>  with HTTP basic auth.
The body is base64-encoded JSON; it is written to <SLURP_DATA_DIR>/<destination>.json.

Environment:
  SLURP_DATA_DIR          default /srv/dis/data
  SLURP_CREDENTIALS_FILE  default /run/secrets/slurp_credentials
                          htpasswd file with bcrypt hashes: htpasswd -cBC 12 <file> <user>
"""
import base64
import binascii
import json
import os
import sys
import tempfile
from urllib.parse import parse_qs

import bcrypt

DATA_DIR = os.environ.get('SLURP_DATA_DIR', '/srv/dis/data')
CREDENTIALS_FILE = os.environ.get('SLURP_CREDENTIALS_FILE', '/run/secrets/slurp_credentials')
MAX_BYTES = 20 * 1024 * 1024

VALID_DESTS = ('fullcalendar', 'calendar', 'ku', 'regnum-groups', 'regnum-officers',
               'regnum-officers-box', 'dc', 'websymp', 'afg', 'tb', 'tuac', 'archery-progression',
               'archery-ranks', 'academyofdefense', 'courtreports', 'laurelroster', 'archery-marshals',
               'bidlist', 'groups-special')


def authorized(environ):
    header = environ.get('HTTP_AUTHORIZATION', '')
    if not header.startswith('Basic '):
        return False
    try:
        user, _, password = base64.b64decode(header[6:]).decode('utf-8').partition(':')
        # read on every request, so users can be changed without a restart
        with open(CREDENTIALS_FILE, encoding='utf-8') as f:
            for line in f:
                name, _, hashed = line.strip().partition(':')
                if name == user and hashed.startswith('$2'):  # bcrypt only
                    return bcrypt.checkpw(password.encode(), hashed.encode())
    except (OSError, ValueError, binascii.Error):
        pass
    return False


def respond(start_response, status, body, headers=()):
    data = body.encode('utf-8')
    start_response(status, [('Content-Type', 'text/plain'), ('Content-Length', str(len(data))), *headers])
    return [data]


def application(environ, start_response):
    if environ.get('PATH_INFO') != '/slurp' or environ.get('REQUEST_METHOD') != 'POST':
        return respond(start_response, '404 Not Found', 'Not found')
    if not authorized(environ):
        return respond(start_response, '401 Unauthorized', 'Unauthorized',
                       [('WWW-Authenticate', 'Basic realm="slurp"')])

    dest = parse_qs(environ.get('QUERY_STRING', '')).get('to', [''])[0]
    if dest not in VALID_DESTS:
        return respond(start_response, '403 Forbidden', 'Not accepted')

    size = int(environ.get('CONTENT_LENGTH') or 0)
    if not 0 < size <= MAX_BYTES:
        return respond(start_response, '400 Bad Request', 'Missing or too large body')
    try:
        data = base64.b64decode(environ['wsgi.input'].read(size))
        json.loads(data)
    except ValueError as e:  # includes base64 and JSON errors
        return respond(start_response, '400 Bad Request', f'Invalid data: {e}')

    # write to a temp file and rename, so nginx never serves a half-written file
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)
    os.chmod(tmp, 0o644)
    os.replace(tmp, os.path.join(DATA_DIR, dest + '.json'))
    print(f'wrote {dest}.json ({len(data)} bytes)', flush=True)
    return respond(start_response, '200 OK', 'Accepted')


if __name__ == '__main__':
    from waitress import serve
    print(f'slurp writing to {DATA_DIR}', flush=True)
    serve(application, host='0.0.0.0', port=8000, max_request_body_size=MAX_BYTES + 1024)
