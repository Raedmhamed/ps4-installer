#!/usr/bin/env python3
"""
PS5 Payload Debug Server
Listens on port 9021 for payload connections and logs output.
"""

import socket
import threading
import time
from datetime import datetime

HOST = '0.0.0.0'
PORT = 9021

def handle_client(conn, addr):
    print(f"[{datetime.now()}] Connection from {addr}")
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            print(f"[{datetime.now()}] {addr}: {data.decode('utf-8', errors='replace').strip()}")
    except Exception as e:
        print(f"[{datetime.now()}] Error with {addr}: {e}")
    finally:
        conn.close()
        print(f"[{datetime.now()}] Disconnected: {addr}")

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)

    print(f"[*] PS5 Debug Server listening on {HOST}:{PORT}")
    print("[*] Waiting for payload connections...")

    try:
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
    except KeyboardInterrupt:
        print("\n[*] Shutting down...")
    finally:
        server.close()

if __name__ == '__main__':
    main()