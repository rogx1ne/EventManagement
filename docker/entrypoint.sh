#!/bin/sh
set -eu

python - <<'PY'
import os
import time

import pymysql

host = os.environ.get("MYSQL_HOST", "127.0.0.1")
port = int(os.environ.get("MYSQL_PORT", "3306"))
user = os.environ.get("MYSQL_USER", "root")
password = os.environ.get("MYSQL_PASSWORD", "")
db = os.environ.get("MYSQL_DATABASE", "event_management")

deadline = time.time() + 60
while True:
    try:
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db)
        conn.close()
        break
    except Exception:
        if time.time() > deadline:
            raise
        time.sleep(1)
PY

python manage.py migrate --noinput

if [ "${DJANGO_COLLECTSTATIC:-0}" = "1" ]; then
  python manage.py collectstatic --noinput
fi

exec "$@"
