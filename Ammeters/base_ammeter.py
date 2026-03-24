import socket
import time
import random
import sys
import os
from abc import ABC, abstractmethod

# Add parent directory to path to import from src
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from src.utils.logger import TestLogger

NotImplementedErrorMsg = "Subclasses must implement this property."

class AmmeterEmulatorBase(ABC):
    def __init__(self, port: int):
        self.port = port
        random.seed(time.time())  # Seed the random number generator for each instance
        self.logger = TestLogger(f"ammeter_{port}")

    def start_server(self):
        """
        Starts the server to listen for client requests.
        The server will run indefinitely, handling one client request at a time.
        """
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', self.port))
            s.listen()
            self.logger.info(f"{self.__class__.__name__} is running on port {self.port}")
            while True:
                conn, addr = s.accept()
                with conn:
                    self.logger.info(f"Connected by {addr}")
                    data = conn.recv(1024)
                    try:
                        if data == self.get_current_command:
                            # Call the specific measure_current() method defined in subclasses
                            current = self.measure_current()
                            conn.sendall(str(current).encode('utf-8'))
                        else:
                            # Send error response if command doesn't match
                            conn.sendall(b'ERROR: Invalid command')
                    except Exception as e:
                        conn.sendall(f'ERROR: {str(e)}'.encode('utf-8'))

    @property
    @abstractmethod
    def get_current_command(self) -> bytes:
        """
        This property must be implemented by each subclass to provide the specific
        command to get the current measurement.
        """
        raise NotImplementedError(NotImplementedErrorMsg)

    @abstractmethod
    def measure_current(self) -> float:
        """
        This method must be implemented by each subclass to provide the specific
        logic for current measurement.
        """
        raise NotImplementedError(NotImplementedErrorMsg)

