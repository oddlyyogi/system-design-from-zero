# System Design from Zero: system-design-from-zero

[![ci](https://github.com/oddlyyogi/system-design-from-zero/actions/workflows/ci.yml/badge.svg)](https://github.com/oddlyyogi/system-design-from-zero/actions/workflows/ci.yml)

The code for the **System Design** video course. We build one link shortener, `shorty`, and grow it from one laptop
towards millions of users, one real bottleneck at a time: estimates, load tests with k6, a load balancer, caching,
database tuning and replicas, sharding, queues, replication and crash tests, resilience patterns, and observability.
Everything runs locally in containers with Docker Compose.

The root of this repository is the project as it is at the end of the latest chapter. Each chapter's finished
project is in [`chapters/`](chapters).

| # | Chapter | Folder |
|---|---------|--------|
| 1 | Design for a Million Users | [chapters/01-design-for-a-million-users](chapters/01-design-for-a-million-users) |
| 2 | Why One Server Falls Over | [chapters/02-why-one-server-falls-over](chapters/02-why-one-server-falls-over) |
| 3 | Make Reads Fast With Caching | [chapters/03-make-reads-fast-with-caching](chapters/03-make-reads-fast-with-caching) |
| 4 | When the Database Is the Bottleneck | [chapters/04-when-the-database-is-the-bottleneck](chapters/04-when-the-database-is-the-bottleneck) |
| 5 | Split Data Across Machines | [chapters/05-split-data-across-machines](chapters/05-split-data-across-machines) |
| 6 | Do Slow Work Later | [chapters/06-do-slow-work-later](chapters/06-do-slow-work-later) |
| 7 | Never Lose Data in a Crash | [chapters/07-never-lose-data-in-a-crash](chapters/07-never-lose-data-in-a-crash) |
| 8 | Stop One Failure Spreading | [chapters/08-stop-one-failure-spreading](chapters/08-stop-one-failure-spreading) |
| 9 | See What Production Is Doing | [chapters/09-see-what-production-is-doing](chapters/09-see-what-production-is-doing) |
| 10 | Design It Start to Finish | [chapters/10-design-it-start-to-finish](chapters/10-design-it-start-to-finish) |

## Use it

```bash
cd chapters/01-design-for-a-million-users   # or any chapter folder, or the root
docker compose up -d --build --wait
curl -s -X POST localhost:8080/links -H 'content-type: application/json' -d '{"url": "https://example.com/"}'
curl -si localhost:8080/1
docker compose down -v
```

Load-test numbers in the videos come from one workstation (a container VM with 2 CPUs and 4 GB), so they are
approximate: use them to compare before and after on the same machine, not as a promise for real servers.

## Versions

Python 3.14, FastAPI 0.167.0, uvicorn 0.56.0, psycopg 3.3.10, PostgreSQL 19.0, nginx 1.30.9, Redis 8.12.2,
k6 2.4.0, RabbitMQ 4.4.1, Prometheus 3.16.0, Grafana 13.4.0, Jaeger 2.23.0.

## License

MIT
