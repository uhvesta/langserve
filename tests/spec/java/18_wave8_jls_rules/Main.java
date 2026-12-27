// 18.5, 5.1.9, 9.3, 15.13, 15.25, 15.9: Wave 8 JLS rules
package p;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

class Main {
    // 1. Java variable named `mut`
    static class Box {
        int value = 42;
    }

    static int mutVariable() {
        final Box mut = new Box();
        int x = mut.value;
                  //^ type: int
        return x;
    }

    // 2. Ternary LUB with TY_VAR
    interface Coll<E> {
        boolean add(E e);
    }

    interface SubSet<E> extends Coll<E> {}

    static <C extends Coll<E>, E> boolean ternaryLubLocal(boolean c, C dups, SubSet<E> set) {
        return (c ? dups : set).add(null);
                              //^ def: 25
    }

    static <C extends Collection<E>, E> boolean ternaryLubJdk(boolean c, C dups, Set<E> set) {
        var ok = (c ? dups : set).add(null);
          //^ type: boolean
        return ok;
    }

    // 3, 5, 6. Implicit public static final interface field, ? extends Throwable on E extends Exception,
    //          and forward type-arg / constructor method-ref qualifier shadowing interface field
    interface Conv<T, E extends Exception> {
        T convert(String s) throws E;
        Conv<String, RuntimeException> ID = s -> s;
        Conv<Url, RuntimeException> Url = Url::new;
           //^ def: 52
                                        //^ def: 52
                                             //^ def: 53
    }

    static class Url {
        Url(String spec) {}
    }

    static void interfaceFieldAndWildcard() {
        var id = Conv.ID;
                    //^ type: Conv<String, RuntimeException>
        Conv<?, ? extends Throwable> c = null;
                                   //^ type: Conv<?, ? extends Throwable>
        if (id == c) {}
    }

    // 4. JLS 5.1.9 raw-to-List<?> subtyping
    static List<String> toList(List<?> raw) {
        return List.of();
    }

    @SuppressWarnings("rawtypes")
    static List<String> rawToWildcard(List raw) {
        var res = toList(raw);
          //^ type: List<String>
        return res;
    }

    // 7. Iterable<?>.forEach(this::append) choosing append(Object) over append(char[])
    void append(Object obj) {}
    void append(char[] chars) {}

    void appendAll(Iterable<?> items) {
        items.forEach(this::append);
                          //^ def: 77
    }

    // 8. Raw diamond target
    interface Cl<T> {}
    static class ExCl<T> implements Cl<T> {}

    @SuppressWarnings("rawtypes")
    static final Cl RAW = new ExCl<>();
                  //^ type: Cl

    static ExCl<Object> unguidedDiamond() {
        var ex = new ExCl<>();
          //^ type: ExCl<Object>
        return ex;
    }

    // 9. Collectors.toMap(Map.Entry::getKey, Map.Entry::getValue)
    static Map<String, Integer> entriesToMap(List<Map.Entry<String, Integer>> entries) {
        Map<String, Integer> m = entries.stream()
                .collect(Collectors.toMap(Map.Entry::getKey, Map.Entry::getValue));
               //^ type: Map<String, Integer>
        return m;
    }
}
