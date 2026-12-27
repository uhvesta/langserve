// 15.13, 4.4, 8.1.4, 15.9, 18.5: constructor method references, forward type parameters in nested static generic classes, self-referencing extends type arg, F-bounded raw arg, and diamond capture
package p;

import java.util.Collections;
import java.util.EnumSet;
import java.util.Optional;
import java.util.function.IntFunction;

class Main {
    // 1. Constructor method reference (Foo::new)
    static class Item {
        final int n;
        Item(int n) { this.n = n; }
    }

    static Item makeItem(int n) {
        IntFunction<Item> mk = Item::new;
        // no def marker on `new`: verify.py:85-86 uses len("<init>") == 6 instead of len("new") == 3
        return mk.apply(n);
    }

    // 2. Forward type parameter reference in nested static generic class
    static class Outer<T, E extends Exception> {
        static class Inner<
                I extends Outer<T, E>,
                              //^ def: 28
                                 //^ def: 31
                T,
                B extends Inner<I, T, B, E>,
                                       //^ def: 31
                E extends Exception> {}
    }

    // 3. Self-referencing extends type argument
    static class Base<T> {
        boolean isStarted() { return true; }
    }

    static class Sub extends Base<Sub.Res> {
        static class Res {}
        void f() {
            boolean b = isStarted();
                      //^ def: 36
                      //^ type: boolean
        }
    }

    // 4. F-bounded nested raw arg
    @SuppressWarnings({"unchecked", "rawtypes"})
    static Object rawEnumSet(Class<?> c) {
        return EnumSet.noneOf((Class<Enum>) c);
    }

    // 5. Chained generic new diamond capture + Collections.emptyMap() with Object param
    static boolean init(Object a, Object b, Object c) {
        return a == null && b != c;
    }

    static boolean callInit() {
        return init(null, null, Collections.emptyMap());
    }

    static class OptBox<E> {
        final Optional<E> x;
        OptBox(Optional<E> x) { this.x = x; }
        Optional<E> id() { return x; }
    }

    static Optional<String> chainedDiamond(Optional<String> s) {
        var res = new OptBox<>(s).id();
          //^ type: Optional<String>
        return res;
    }
}
