// 4.8 type arguments may not be supplied to a non-static member type of a raw type
class Outer<T> {
    class Inner<U> {
        U val;
    }
    static class Stat<V> {
        V val;
    }
}

class Main {
    void f() {
        Outer.Inner raw = null;
        Outer<String>.Inner<Integer> ok = null;
        Outer.Stat<Integer> okStat = null;
        Outer.Inner<Integer> bad = null; // ERROR improperly formed type
    }
}
