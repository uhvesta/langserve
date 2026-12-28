interface Stub {}

interface Element extends Stub {}

abstract class Serializer<T extends Stub, P extends Stub> {
    abstract T read(String in, P parent);
}

abstract class ElementSerializer<T extends Element> extends Serializer<T, Element> {}

abstract class Kind<T extends Element, X> extends ElementSerializer<T> {}

// The supertypes of a raw type are erased too, so `P` is `Stub` here (JLS 4.8).
class Main {
    Kind raw = new Kind() {
        @Override
        Stub read(String in, Stub parent) { return null; }
    };

    Kind<Element, String> whole = new Kind<>() {
        @Override
        Element read(String in, Element parent) { return null; }
    };

    Kind<Element, String> bad = new Kind<>() { // ERROR not-abstract
        // In the body of `<>` every method has to override one (JLS 15.9.5).
        Element read(String in, Integer parent) { return null; } // ERROR bad-override
    };
}
