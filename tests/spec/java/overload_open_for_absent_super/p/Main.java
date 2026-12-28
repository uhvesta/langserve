package p;

import java.util.function.BiConsumer;
import java.util.function.Consumer;
import lib.missing.Base;

interface Context {}

interface Updater {}

abstract class Owner implements Base {}

abstract class Ref extends Owner implements Element {
    void see(Main m) { Main.walk(this, "", this); }
}

// Which overload is meant depends on supertypes that are not at hand, so nothing follows from the first one.
class Main {
    static String update(Context c, Consumer<Updater> u) { return ""; }

    static <E extends Element> Integer update(E e, Consumer<E> u) { return 1; }

    static <E extends Element> Integer update(E e, BiConsumer<E, Updater> u) { return 1; }

    static String[] join(String[] a, String... b) { return a; }

    static <T> T[] join(T[] a, T[] b) { return a; }

    static boolean[] add(boolean[] a, boolean b) { return a; }

    static <T> T[] add(T[] a, T b) { return a; }

    static void walk(Element at, String name, Element roof) {}

    static void walk(Owner at, String name, Element roof) {}

    static void take(Ref r) {}

    static void any(Element e) {}

    void ok(Ref r, Ref[] a, Ref[] b, Base base, boolean flag) {
        update(r, e -> { take(e); });
        Integer n = update(r, e -> take(e));
        Ref[] c = join(a, b);
        Object[] d = add(base.hashCode() > 0 ? a : b, flag);
        walk(r, "", r);
        Object[] e = add(base.all(), flag);
        give(base.self(), x -> { any(x); });
    }

    static Integer give(Context c, Consumer<Updater> u) { return 1; }

    static <E extends Element> Integer give(E e, Consumer<E> u) { return 1; }

    // Both give an Integer, but what `e` is depends on which one it is.
    Integer same(Ref r) { return give(r, e -> { take(e); }); }

    static void known(Element e, Context c) {
        update(c, u -> take(u)); // ERROR
        Ref[] r = join(new String[0], ""); // ERROR type-mismatch
    }
}
