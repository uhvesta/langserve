import java.util.Iterator;

interface Test<T> { boolean on(T t); }

class A {}

class B {}

class Main {
    static <T> T find(T[] a, Test<? super T> t) { return null; }

    static <T> T find(Iterable<? extends T> i, Test<? super T> t) { return null; }

    static <T> T find(Iterable<? extends T> i, T same) { return null; }

    static <T> T find(Iterator<? extends T> i, Test<? super T> t) { return null; }

    static <T> T only(Iterable<? extends T> i, Test<? super T> t) { return null; }

    // `Test<B>` is no test of an `A`, but it is an object to look for among them.
    boolean m(Iterable<A> as) { return find(as, (Test<B>) b -> true) != null; }

    boolean bad(Iterable<A> as) { return only(as, (Test<B>) b -> true) != null; } // ERROR wrong-arguments
}
