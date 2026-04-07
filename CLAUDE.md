# OpenClaw

Containerised sandbox environment with transparent HTTP/HTTPS filtering.

## Architecture

```
openclaw container
  ├─ sidecar (shares network namespace via network_mode: service:openclaw)
  │    └─ iptables REDIRECT :80/:443 → :12345
  ├─ proxy.py (port 12345) — peeks SNI/Host without decrypting, tunnels via CONNECT to tinyproxy
  └─ tinyproxy (port 8888) — applies blacklist/whitelist filtering
coredns (172.20.0.53) — needed because Docker's internal resolver (127.0.0.11) won't forward external queries
```

## Non-obvious gotchas

**tinyproxy Filter requires literal double quotes in conf:**
```
Filter "/blacklist"   # correct
Filter /blacklist     # silently broken — regex in conf.c expects quoted strings
```

**Don't set `http_proxy`/`https_proxy` in the container** — the transparent proxy handles routing automatically; setting those env vars causes double-proxying.

**Sidecar restarts:** iptables rules live in the sidecar's network namespace. If `openclaw` restarts, `sidecar` must also restart or the new namespace has no rules. `watchdog.sh` (running as `openclaw-watchdog.service` on the host) handles this via `docker wait app-openclaw-1`.

**`HOME_DIR` env var** must be set before running `docker compose up` — it maps the persistent home directory into the container.

## Deployment

```bash
# Start
HOME_DIR=/home/openclaw/app/home docker compose up -d

# Enable watchdog (host)
sudo cp openclaw-watchdog.service /etc/systemd/system/
sudo systemctl enable --now openclaw-watchdog

# Enter container
docker exec -it app-openclaw-1 bash
```

## Filtering

Edit `tinyproxy/blacklist` (or `whitelist`) and restart tinyproxy — no rebuild needed, file is mounted.
Toggle mode in `tinyproxy/tinyproxy.conf`: `FilterDefaultDeny No` (blacklist mode) / `Yes` (whitelist mode).
