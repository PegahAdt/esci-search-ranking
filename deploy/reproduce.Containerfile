# A clean machine for reproducing one result: PostgreSQL 16 and uv, nothing else from this project.
FROM docker.io/library/postgres:16
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
ENV PATH=/usr/lib/postgresql/16/bin:$PATH
