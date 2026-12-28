// 4.10, 8.1.4: a class whose supertype holds ever larger instances of itself
// (with `? super` in it javac itself overflows its stack: "java: types that grow for ever" in engine/sem has that one)
class P<T> { T get() { return null; } }

class D<X> extends P<D<D<X>>> { }

class Main {
    static void g(D<String> d) {
        P<D<D<String>>> p = d;
        var o = d.get().get();
          //^ type: D<D<D<String>>>
        P<String> q = d; // ERROR D<D<String>> is not String
    }
}
