"""What a generic function gives is as sure as what it was given: others may have set the attribute."""
from copy import deepcopy


class Connection:
    called = None

    def request(self, **kw):
        self.called = kw


def ask(connection):
    connection.request(data={})


def test():
    connection = Connection()
    ask(connection)
    call = deepcopy(connection.called)
    call["data"]["x"] = 1  # ERROR~ may be None
    print(call)


class Client:
    connection = None


def test_client():
    client = Client()
    client.connection = Connection()
    client.connection.request(data={})
    call = deepcopy(client.connection.called)
    call["data"]["x"] = 1  # ERROR~ may be None
    print(call)


test()
test_client()


def later():
    deepcopy(5)["x"]  # ERROR!
