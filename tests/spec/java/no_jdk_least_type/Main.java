// 18.4: the least type of several is not that of the last one
class Main {
    static class Future<V> { }
    static class Items<E> {
        static <E> Items<E> of(E a, E b, E c) { return null; }
        static <E> Items<E> pair(E a, Items<E> b) { return null; }
    }
    static class Combiner { Combiner(boolean b, Items<? extends Future<?>> all) { } }

    static class Three<A, B, C> extends Combiner {
        Three(Future<A> a, Future<B> b, Future<C> c) { super(true, Items.of(a, b, c)); }
    }

    static void g(Future<Main> a, Items<Future<Combiner>> b) {
        new Combiner(1, null); // ERROR an int is no boolean
    }
}
