// 5.1.10, 18.5.2: a lambda's result whose type is a captured F-bounded wildcard
import java.util.function.*;

class Main {
    static abstract class Base<SELF extends Base<SELF, A>, A> {
        A actual;
        SELF self;
        SELF with(@SuppressWarnings("rawtypes") Base other) { return self; }
        <N extends Base<?, ?>> N go(Supplier<N> s, Supplier<N> none) { return s.get(); }

        Str<?> asString() {
            return go(() -> { return that(actual.toString()).with(self); }, Leaf::none);
        }
        Str<?> direct() {
            return go(() -> that("").with(self), () -> null);
        }
    }

    static class Str<SELF extends Str<SELF>> extends Base<SELF, String> {}
    static class Leaf extends Str<Leaf> { static Leaf none() { return null; } }

    static Str<?> that(String s) { return new Leaf(); }

    static void f(Str<?> s) {
        var c = s.with(null);
          //^ type: Str<?>
    }
}
