// 15.12.2: which overload is meant is not known when the types are not
import java.util.ArrayList;
import java.util.Comparator;

class Main<T> {
    static abstract class Items<E> extends ArrayList<E> { }

    <U extends T> Main<U> compound(Comparator<? super U> second) { return null; }
    static <T> Main<T> compound(Iterable<? extends Comparator<? super T>> all) { return null; }

    void only(int n) { }
    static void only(Main<?> m) { }

    static void f(Items<Comparator<String>> items) {
        Main<String> m = Main.compound(items);
        Main.only(1); // ERROR needs an instance
    }
}
