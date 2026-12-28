interface Draw<T> {}

class Combo<T> {
    class Inner implements Draw<T> {
        Draw<? super T> next;
    }

    static class Nested<T> implements Draw<T> {}
}

class Main<T> {
    void m(Draw<? super T> d, Object o) {
        if (d instanceof Combo<? super T>.Inner in) {
            Draw<? super T> n = in.next;
        }
        if (d instanceof Combo.Nested<? super T> x) {}
        if (o instanceof Combo.Nested<String> y) {} // ERROR unsafe-instanceof
    }
}
