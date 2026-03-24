from socket import socket, AF_INET, SOCK_STREAM
import sys
import os

# Add parent directory to path to import from src
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from src.utils.logger import TestLogger

logger = TestLogger("ammeter_client")

def request_current_from_ammeter(port: int, command: bytes):
    with socket(AF_INET, SOCK_STREAM) as s:
        s.connect(('localhost', port))
        s.sendall(command)
        data = s.recv(1024)
        if data:
            logger.info(f"Received current measurement from port {port}: {data.decode('utf-8')} A")
        else:
            logger.warning("No data received.")

