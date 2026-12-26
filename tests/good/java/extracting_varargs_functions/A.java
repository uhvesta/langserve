import java.util.List;
import java.util.function.Function;
class A {
    static abstract class Base<S extends Base<S, X>, X> {
        X actual;
        <T> Base<?, T> extracting(Function<? super X, T> f) { return null; }
        <R extends Base<?, ?>> R extracting(Function<? super X, ?> f, Maker<R> m) { return null; }
        @SafeVarargs final L<Object> extracting(Function<? super X, ?>... fs) { return null; }
    }
    interface Maker<R extends Base<?, ?>> { R make(Object o); }
    static class L<E> extends Base<L<E>, List<E>> { @SafeVarargs final L<E> contains(E... es) { return this; } }
    static class O<X> extends Base<O<X>, X> {}
    static class Name { String getFirst() { return ""; } String getLast() { return ""; } }
    static void f(O<Name> o) { o.extracting(Name::getFirst, Name::getLast).contains("a", "b"); }
}
