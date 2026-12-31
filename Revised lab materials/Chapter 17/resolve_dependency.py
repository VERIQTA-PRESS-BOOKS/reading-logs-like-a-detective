import argparse
import socket
import sys

parser = argparse.ArgumentParser()
parser.add_argument("hostname")
parser.add_argument("--port", type=int, default=443)
args = parser.parse_args()

try:
    results = socket.getaddrinfo(
        args.hostname,
        args.port,
        type=socket.SOCK_STREAM,
    )
except socket.gaierror as exc:
    print(
        f"Resolution failed: {exc.errno}: {exc}",
        file=sys.stderr,
    )
    sys.exit(2)

seen = set()

for family, socktype, protocol, canonname, address in results:
    key = (family, address)

    if key not in seen:
        seen.add(key)
        print(f"{family.name}: {address}")