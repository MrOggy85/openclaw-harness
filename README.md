# OpenClaw Harness

A network harness for running the OpenClaw autonomous AI agent with monitored and controllable outbound traffic.

## Why

OpenClaw is an autonomous AI agent — it runs on its own and makes network requests as part of its work: installing packages, calling APIs, fetching resources. Without any guardrails, it has unrestricted access to the internet from wherever it runs.

This project wraps OpenClaw in a controlled environment. All outbound HTTP and HTTPS traffic is intercepted and checked against a filter list before it leaves the machine. You can see what the agent is reaching out to and block domains it should not be touching — without the agent needing any special configuration. It just runs normally inside its container, unaware that its traffic is being watched.

## How it works

Four containers compose the stack:

**openclaw** — the sandbox where the agent runs. A Debian environment with the usual developer toolchain (Node.js, Python, git, etc.) pre-installed. Outbound DNS is pointed at CoreDNS rather than Docker's default resolver.

**sidecar** — a privileged helper that shares the openclaw network namespace. On startup it installs iptables rules that silently redirect all port 80 and 443 traffic to a local Python proxy, then exits to the background. Because it shares the namespace, its rules apply directly to openclaw's traffic.

**proxy.py** — a small transparent TCP proxy (runs in openclaw's network namespace). For HTTPS it peeks at the TLS ClientHello and extracts the SNI hostname without decrypting anything. For plain HTTP it reads the `Host` header. Either way, it opens an HTTP CONNECT tunnel through tinyproxy using the real hostname, so filtering works even for HTTPS.

**tinyproxy** — the actual filtering layer. Receives CONNECT requests from the proxy, checks the hostname against the configured filter list, and either allows or blocks the connection.

**CoreDNS** — a DNS resolver on the internal network at `172.20.0.53`. Docker's built-in resolver (`127.0.0.11`) only resolves container names and does not forward external queries, so CoreDNS handles that.

### Network diagram

```
openclaw process
    │
    │ tcp :80 / :443
    ▼
iptables REDIRECT (sidecar, shared netns)
    │
    ▼ :12345
proxy.py — peeks SNI / Host header
    │
    │ HTTP CONNECT hostname:port
    ▼ :8888
tinyproxy — checks blacklist/whitelist
    │
    ▼
internet
```

## Filtering

Edit `tinyproxy/blacklist` or `tinyproxy/whitelist` and restart tinyproxy — no image rebuild required, the file is volume-mounted.

Switch modes in `tinyproxy/tinyproxy.conf`:

```
FilterDefaultDeny No   # blacklist mode: allow everything except listed domains
FilterDefaultDeny Yes  # whitelist mode: block everything except listed domains
```

## Acknowledgements

- [tinyproxy](https://tinyproxy.github.io/) — lightweight HTTP/HTTPS proxy with filter support
- [CoreDNS](https://coredns.io/) — flexible DNS server used as the internal resolver
- [Docker](https://www.docker.com/) — container runtime and compose orchestration
- [Debian](https://www.debian.org/) — base image for the openclaw and tinyproxy containers
- [Alpine Linux](https://alpinelinux.org/) — base image for the sidecar container
- [Node.js](https://nodejs.org/) — JavaScript runtime pre-installed in the sandbox
