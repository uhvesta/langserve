# two attributes that are worked out from each other, through a method whose result is not written
import socket


class Server:
    def __init__(self, port=0):
        self.port = port

    def run(self):
        self.sock = self._create()
        self.port = self.sock.getsockname()[1]

    def _create(self):
        s = socket.socket()
        s.bind(("a", self.port))
        return s

    def accept(self):
        return self.sock.accept()[0]
                   #^ type: socket
