// Every bound of a type parameter has its overloads (JLS 4.4, 4.9).
class Main {
    static class Token {}

    static class Key {}

    interface TokenTrait<T> {
        T credential(Token t);
    }

    interface KeyTrait<T> {
        T credential(Key k);
    }

    <T extends TokenTrait<T> & KeyTrait<T>> T set(T builder, boolean b) {
        if (b) { return builder.credential(new Key()); }
        return builder.credential(new Token());
    }

    <T extends TokenTrait<T> & KeyTrait<T>> T no(T builder) {
        return builder.credential("key"); // ERROR
    }
}
