#!/usr/bin/env python3
"""
Transparent TCP proxy.
For HTTPS: extracts SNI from TLS ClientHello so tinyproxy can filter by hostname.
For HTTP:  extracts Host header for the same reason.
Tunnels all traffic via HTTP CONNECT to tinyproxy.
"""
import os, socket, struct, threading

TINYPROXY_IP   = os.environ["TINYPROXY_IP"]
TINYPROXY_PORT = 8888
LISTEN_PORT    = 12345
SO_ORIGINAL_DST = 80  # SOL_IP / SO_ORIGINAL_DST


def original_dst(sock):
    data = sock.getsockopt(socket.SOL_IP, SO_ORIGINAL_DST, 16)
    port = struct.unpack_from("!H", data, 2)[0]
    addr = socket.inet_ntoa(data[4:8])
    return addr, port


def extract_sni(data):
    """Parse SNI hostname from a TLS ClientHello record (plaintext extension)."""
    try:
        if len(data) < 5 or data[0] != 0x16:  # TLS handshake record
            return None
        offset = 9  # skip: record header(5) + handshake type(1) + length(3)
        offset += 2 + 32  # version(2) + random(32)
        if offset >= len(data):
            return None
        offset += 1 + data[offset]  # session_id_len + session_id
        if offset + 2 >= len(data):
            return None
        offset += 2 + struct.unpack_from("!H", data, offset)[0]  # cipher suites
        if offset >= len(data):
            return None
        offset += 1 + data[offset]  # compression methods
        if offset + 2 >= len(data):
            return None
        ext_end = offset + 2 + struct.unpack_from("!H", data, offset)[0]
        offset += 2
        while offset + 4 <= ext_end:
            ext_type = struct.unpack_from("!H", data, offset)[0]
            ext_len  = struct.unpack_from("!H", data, offset + 2)[0]
            offset  += 4
            if ext_type == 0 and offset + 5 <= ext_end:  # server_name extension
                name_len = struct.unpack_from("!H", data, offset + 3)[0]
                if offset + 5 + name_len <= ext_end:
                    return data[offset + 5:offset + 5 + name_len].decode("ascii")
            offset += ext_len
    except Exception:
        pass
    return None


def extract_http_host(data):
    """Pull the Host header value from an HTTP request."""
    try:
        for line in data.decode("ascii", errors="replace").split("\r\n")[1:]:
            if line.lower().startswith("host:"):
                return line.split(":", 1)[1].strip().split(":")[0]
    except Exception:
        pass
    return None


def pipe(src, dst):
    try:
        while chunk := src.recv(65536):
            dst.sendall(chunk)
    except OSError:
        pass
    finally:
        for s in (src, dst):
            try: s.shutdown(socket.SHUT_RDWR)
            except: pass
            try: s.close()
            except: pass


def handle(client):
    upstream = None
    try:
        ip, port = original_dst(client)

        # Peek at first bytes to extract hostname without consuming the data
        first = client.recv(4096, socket.MSG_PEEK)
        if port == 443:
            host = extract_sni(first) or ip
        else:
            host = extract_http_host(first) or ip

        upstream = socket.create_connection((TINYPROXY_IP, TINYPROXY_PORT))
        upstream.sendall(
            f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n\r\n".encode()
        )

        # Read tinyproxy's response
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = upstream.recv(256)
            if not chunk:
                return
            buf += chunk

        if b" 200 " not in buf:
            print(f"proxy: CONNECT {host}:{port} blocked/failed: {buf[:80]}", flush=True)
            return

        print(f"proxy: tunnelling {host}:{port}", flush=True)
        t = threading.Thread(target=pipe, args=(upstream, client), daemon=True)
        t.start()
        pipe(client, upstream)
        t.join()

    except Exception as e:
        print(f"proxy: error: {e}", flush=True)
    finally:
        for s in (client, upstream):
            if s:
                try: s.close()
                except: pass


server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", LISTEN_PORT))
server.listen(256)
print(f"proxy: listening on :{LISTEN_PORT}", flush=True)
while True:
    client, _ = server.accept()
    threading.Thread(target=handle, args=(client,), daemon=True).start()
