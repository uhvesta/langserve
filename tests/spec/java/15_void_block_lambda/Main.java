// 15.12.2.1: a block without a value goes only where nothing is returned, one with a value only where one is
import java.util.function.*;

class Main {
    interface ToBool<T> { boolean apply(T t); }
    static class Box {
        boolean all(ToBool<String> f, boolean top) { return true; }
        void all(Consumer<String> f, boolean top) { }
        boolean each(Predicate<String> f) { return true; }
        boolean each(Predicate<String> f, boolean top) { return true; }
        void each(Consumer<String> f) { }
        void each(Consumer<String> f, boolean top) { }
        final boolean each(Predicate<String> f, Box b, boolean i, boolean top) { return true; }
    }
    static class Sub extends Box {
        @Override boolean all(ToBool<String> f, boolean top) { return false; }
        @Override void all(Consumer<String> f, boolean top) { }
    }
    int n;
    void f(Sub b) {
        b.all((w) -> { if (w.isEmpty()) { n++; } }, false);
        b.all(w -> { return w.isEmpty(); }, false);
        b.each(r -> { if (r.isEmpty()) { n++; } });
        b.each(r -> { if (r.isEmpty()) { return; } n++; });
        b.each(r -> { if (r.isEmpty()) { return true; } return false; });
        b.each(r -> { n = r.length(); }, true);
        b.each(r -> { if (r.isEmpty()) throw new IllegalStateException(); });
        b.each(r -> { for (char c : r.toCharArray()) n += c; });
        b.each(r -> { while (n > 2) n--; });
        b.each(r -> { throw new IllegalStateException(); }); // ERROR ambiguous: it fits either
        b.each(r -> r.isEmpty()); // ERROR ambiguous
    }
}
