# sepolia-node-lab

A hands-on lab for running an **Ethereum Sepolia full node** on Google Cloud, with monitoring, an ERC-20 event indexer, and a small API for a dApp.

## Architecture

```
                 Internet (P2P: 30303, 9000, 9001)
                              │
┌─────────────────────────────┴──────────────────────────────┐
│ GCP VM (e2-standard-4, Jakarta)                            │
│                                                            │
│  Geth v1.17.11  ◄── Engine API (JWT) ──►  Lighthouse v8.3.3│
│     │ RPC 127.0.0.1:8545                                   │
│     ▼                                                      │
│  indexer.py (systemd timer, every minute)                  │
│     │  eth_getLogs in 1,000-block chunks, up to finalized  │
│     ▼                                                      │
│  PostgreSQL 17 ──► api.py (FastAPI, 127.0.0.1:8000)        │
│                       └─► accessed via SSH tunnel          │
│                                                            │
│  Prometheus + Grafana + node-exporter (alerts to Telegram) │
└────────────────────────────────────────────────────────────┘
```

## Repository layout

| Folder | Contents |
|---|---|
| `node/` | Docker Compose for Geth, Lighthouse, Prometheus, Grafana, node-exporter |
| `indexer/` | ERC-20 `Transfer` event indexer, transfer-history API, table schema |
| `systemd/` | Service and timer units for the indexer and the API |
| `k8s/` | Geth `--dev` as a StatefulSet (`geth.yaml`) and a custom Helm chart (`geth-chart/`), tested on k3s |

## Design decisions

- **Split storage**: Geth state on SSD (240 GB); Geth ancient data and the Lighthouse database on HDD (1 TB).
- **Disk savings**: Geth log index disabled (`--history.logs.disable`), transaction index limited to the last 90,000 blocks.
- **The indexer only reads up to the _finalized_ block**, so it never has to handle reorgs.
- **Idempotent indexer**: uses a checkpoint and `ON CONFLICT DO NOTHING`, so it is safe to re-run.

## Security and operations

- Only P2P ports are exposed to the internet. RPC, Engine API, Postgres, Grafana, Prometheus, and the API are bound to `127.0.0.1` or the internal Docker network only.
- No secrets in code. The database password is read from the `PG_DSN` environment variable, which systemd provides via `EnvironmentFile`. See `.env.example`.
- Client versions are pinned (no `latest`/`stable` tags).
- `stop_grace_period: 3m` for Geth. In testing, a clean Geth shutdown took 12.1 seconds, longer than Docker's 10-second default.

## Running it

1. Create the JWT secret: `openssl rand -hex 32 > jwt/jwt.hex`
2. Adjust the volume paths in `node/docker-compose.yml`, then run `docker compose up -d`.
3. Start PostgreSQL and create the tables from `indexer/schema.sql`.
4. Fill in `/etc/dani/indexer.env` based on `.env.example` (`chmod 600`).
5. Install the units in `systemd/`, then run `systemctl enable --now dani-api dani-indexer.timer`.

## Notes

This is a learning project, not intended for production. The indexed token is a test token on Sepolia (`0xD2385318480C3e2E9661C2b2439B10Ed2deCEb52`).
