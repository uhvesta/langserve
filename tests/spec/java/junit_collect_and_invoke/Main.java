// 15.12.2, 18.5.2: what a call is for reaches the generic calls and constructor references in its arguments
import static java.util.stream.Collectors.groupingBy;
import static java.util.stream.Collectors.toCollection;

import java.lang.reflect.Constructor;
import java.lang.reflect.Executable;
import java.lang.reflect.Method;
import java.util.*;
import java.util.concurrent.Callable;
import java.util.function.Function;
import java.util.stream.Stream;

class Main {
    static class Try<V> { static <V> Try<V> call(Callable<V> c) { return null; } }

    static Try<Collection<Integer>> collect(List<String> xs) {
        return Try.call(() -> {
            List<String> ys = new ArrayList<>(xs);
            return ys.stream().map(y -> {
                try { return y.length(); } catch (RuntimeException e) { throw e; }
            }).collect(toCollection(LinkedHashSet::new));
        });
    }

    static Try<Set<Integer>> collectSet(List<String> xs) {
        return Try.call(() -> { return xs.stream().map(y -> { return y.length(); }).collect(toCollection(LinkedHashSet::new)); });
    }

    interface Decl { record M(String s) implements Decl { } record F(Integer i) implements Decl { } }

    static Stream<Decl> flat(Stream<String> ms, Stream<Integer> fs) {
        return Stream.of(ms.map(Decl.M::new), fs.map(Decl.F::new), fs.map(Decl.F::new)).flatMap(Function.identity());
    }

    static Stream<Decl.M> flatWrong(Stream<Integer> fs) {
        return Stream.of(fs.map(Decl.F::new), fs.map(Decl.F::new)).flatMap(Function.identity()); // ERROR an F is no M
    }

    static void collectWrong(List<String> xs) {
        Set<String> a = xs.stream().map(y -> y.length()).collect(toCollection(LinkedHashSet::new)); // ERROR Integer is not String
        List<String> b = xs.stream().collect(toCollection(LinkedHashSet::new)); // ERROR no List
    }

    static void group(List<Number> xs, Function<Number, Integer> f, Function<Integer, String> g) {
        Map<String, List<Number>> m = xs.stream().collect(
            groupingBy(f.andThen(g), LinkedHashMap::new, toCollection(ArrayList::new)));
        Function<Number, String> h = f.andThen(g);
        Map<Integer, List<Number>> k = xs.stream().collect( // ERROR the key is a String
            groupingBy(h, LinkedHashMap::new, toCollection(ArrayList::new)));
        Map<String, Set<Number>> s = xs.stream().collect( // ERROR an ArrayList is no Set
            groupingBy(h, LinkedHashMap::new, toCollection(ArrayList::new)));
    }

    interface Context { }
    interface Supplier { Context get(Object o); }
    interface Registry { }
    static class MutableRegistry implements Registry { }
    interface Invocation<T> { T proceed() throws Throwable; }
    interface Call<E extends Executable, T> { T apply(Object interceptor, Invocation<T> i, E e, Context c) throws Throwable; }

    static class Invoker {
        <T> T invoke(Constructor<T> c, Object outer, Supplier s, Registry r, Call<Constructor<T>, T> call) { return null; }
        <T> T invoke(Method m, Object target, Context s, Registry r, Call<Method, T> call) { return null; }
    }

    static <E extends Executable, T> Call<E, T> passthrough() { return (a, i, e, c) -> i.proceed(); }
    static <T> Call<Method, T> methodsOnly() { return null; }

    static void method(Invoker i, Method m, Context c, MutableRegistry r) { i.invoke(m, "", c, r, passthrough()); }

    static <T> T constructor(Invoker i, Constructor<T> k, Context c, MutableRegistry r) {
        return i.invoke(k, null, __ -> c, r, passthrough());
    }

    static <T> void wrong(Invoker i, Method m, Constructor<T> k, Context c, MutableRegistry r) {
        i.invoke(m, "", c, "r", passthrough()); // ERROR a String is no Registry
        i.invoke(k, null, __ -> c, r, methodsOnly()); // ERROR made for methods
    }
}
