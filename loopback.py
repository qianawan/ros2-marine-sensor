"""Small UDP control experiment on localhost. No ROS or DDS involved."""
import random
import socket
from compare import compare

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as rx, socket.socket(
        socket.AF_INET, socket.SOCK_DGRAM) as tx:
    rx.bind(('127.0.0.1', 0))
    rx.settimeout(0.2)
    for skip in (0, 0.1, 0.3):
        rng = random.Random(42)
        source, received = [], []
        for seq in range(1, 101):
            omitted = rng.random() < skip
            source.append(dict(seq=seq, event='skipped' if omitted else 'published'))
            if not omitted:
                tx.sendto(str(seq).encode(), rx.getsockname())
        while True:
            try:
                received.append(dict(seq=int(rx.recv(64))))
            except socket.timeout:
                break
        result = compare(source, received)
        print(f"skip={skip} published={result['published']} received={result['unique_received']} missing={result['not_observed']}")
