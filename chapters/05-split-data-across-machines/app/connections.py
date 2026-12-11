import os

import psycopg

conns = []
for i in range(1, 201):
    try:
        conns.append(psycopg.connect(os.environ["DATABASE_URL"]))
    except psycopg.OperationalError as error:
        print(f"connection {i} failed: {error}")
        break
print(f"opened {len(conns)} connections")
