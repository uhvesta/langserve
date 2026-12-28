class Stub {
    static class Maker {}
}

interface Holder {
    Object Stub = new Stub.Maker();
    Object other = new Stub.Taker(); // ERROR
}

// After `new` stands a type, so the field of the same name does not count (JLS 6.5).
class Main {
    int Stub;

    Object m() { return new Stub.Maker(); }
}
