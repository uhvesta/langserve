// 15.12.2.6: a raw `new C()` passed for a parameterized type erases what the call returns
import java.util.*;
import java.util.function.*;

class Main {
    static class ByTime<T extends Number> implements Consumer<List<T>> {
        @Override public void accept(List<T> d) {}
    }

    static <T extends Comparable<T>> Consumer<Deque<T>> none() { return x -> {}; }

    static void f(Consumer<List<Number>> l) {
        Consumer<Deque<String>> c = none().andThen(new ByTime());
        Consumer<Deque<String>> d = l.andThen(new ByTime<>()); // ERROR nothing raw is passed
    }
}
