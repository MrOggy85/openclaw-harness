#!/bin/sh
set -e
sleep 2

TINYPROXY_IP=$(getent hosts tinyproxy | awk '{print $1}')

# Default route so routing succeeds and iptables REDIRECT fires
ip route add default via 172.20.0.1 dev eth0 2>/dev/null || true

# Start transparent proxy in background
TINYPROXY_IP="$TINYPROXY_IP" python3 /proxy.py &

# Idempotent chain: flush on restart, create on first run
iptables -t nat -N PROXY_REDIRECT 2>/dev/null || iptables -t nat -F PROXY_REDIRECT
iptables -t nat -C OUTPUT -j PROXY_REDIRECT 2>/dev/null || iptables -t nat -I OUTPUT 1 -j PROXY_REDIRECT

# Exclude tinyproxy itself and loopback to avoid loops
iptables -t nat -A PROXY_REDIRECT -d "$TINYPROXY_IP" -j RETURN
iptables -t nat -A PROXY_REDIRECT -o lo -j RETURN

# Redirect HTTP and HTTPS through the local proxy
iptables -t nat -A PROXY_REDIRECT -p tcp --dport 80  -j REDIRECT --to-ports 12345
iptables -t nat -A PROXY_REDIRECT -p tcp --dport 443 -j REDIRECT --to-ports 12345

tail -f /dev/null
