// 18.2, 18.5, 6.3, 15.25: header scope exclusion, array ternary inference, raw functional lambda erasure, comparison-op generic return, subtype widening in Arrays.asList & Ordering.natural().reverse(), and chained Map.of LUB
import java.lang.annotation.ElementType;
import java.lang.annotation.Target;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

@Target(ElementType.TYPE)
@interface Ann {
    enum Target { SELF }
}

interface Builder<T> {}

class Impl implements Builder<Integer> {
                    //^ def: 15
    public static class Builder {}
}

class Main {
    static int pick(String s) { return 1; }
    static int pick(String[] xs) { return 2; }

    static String[] arrTernary(String[] a, String[] b, boolean c) {
        int chosen = pick(a != null ? a : (b != null ? b.clone() : new String[0]));
                   //^ def: 24
        var x = Arrays.asList(a == null ? new String[0] : a);
          //^ type: List<String>
        return c && chosen > 0 ? a : (b != null ? b.clone() : new String[0]);
    }

    @FunctionalInterface
    interface RawFn<T, U> {
        void accept(T t, U u);
        @SuppressWarnings("rawtypes")
        RawFn NOP = (t, u) -> {};
                   //^ type: Object
                      //^ type: Object
    }

    static <T> T getVal() { return null; }

    static boolean hasVal() {
        return getVal() != null;
             //^ type: Object
    }

    static class Base {}
    static class Sub extends Base {}
    static class Wrap {
        Wrap(List<Base> xs) {}
    }

    static Wrap wrapSub() {
        return new Wrap(Arrays.asList(new Sub[0]));
                             //^ type: List<Base>
    }

    static class Ordering<T> implements Comparator<T> {
        @Override public int compare(T a, T b) { return 0; }
        @SuppressWarnings("rawtypes")
        static <C extends Comparable> Ordering<C> natural() { return new Ordering<>(); }
        <S extends T> Ordering<S> reverse() { return new Ordering<>(); }
    }

    static Comparator<String> revNatural() {
        Ordering<String> ord = Ordering.natural().reverse();
                                                //^ type: Ordering<String>
        return ord;
    }

    static Map<Class<?>, Function<String, ?>> mapOfLUB() {
        Map<Class<?>, Function<String, ?>> m = Map.of(String.class, s -> s, Integer.class, Integer::valueOf);
                                                 //^ type: Map<Class<?>, Function<String, ?>>
        return m;
    }
}
