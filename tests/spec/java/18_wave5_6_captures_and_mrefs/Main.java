// 18.5, 15.13, 5.1.10: Wave 5 & 6 capture preservation, downcast target, unbound/bound mrefs, raw targets, and chained builder inference
package p;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.TimeZone;
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.function.Supplier;

class Main {
    // 1. FluentFuture-style downcast target + Sets/Lists.newArrayList-style ? extends capture preservation
    static class BaseFuture<V> {}
    static class SubFuture<V> extends BaseFuture<V> {}
    static <V> BaseFuture<V> catching(BaseFuture<? extends V> base) { return null; }
    static <V> SubFuture<V> castCatching(BaseFuture<V> base) {
        var res = (SubFuture<V>) catching(base);
          //^ type: SubFuture<V>
        return res;
    }

    static <E> ArrayList<E> newArrayList(Iterable<? extends E> elements) { return new ArrayList<>(); }
    static void capturePreservation(Iterable<? extends String> elements) {
        var list = newArrayList(elements);
          //^ type: ArrayList<? extends String>
        ArrayList<String> exact = newArrayList(elements);
        if (list == exact) {}
    }

    // 2. ExtendedMessageFormat-style coll.stream().anyMatch(Objects::nonNull)
    static boolean anyNonNull(Collection<?> coll) {
        var res = coll.stream().anyMatch(Objects::nonNull);
          //^ type: boolean
        return res;
    }

    // 3. Maps.keyPredicateOnEntries-style compose(pred, Entry::getKey)
    static <A, B> Predicate<A> compose(Predicate<B> predicate, Function<A, ? extends B> function) { return null; }
    static <K> Predicate<Map.Entry<K, ?>> keyPredicateOnEntries(Predicate<? super K> pred) {
        Predicate<Map.Entry<K, ?>> res = compose(pred, Map.Entry::getKey);
                                 //^ type: Predicate<Map.Entry<K, ?>>
        return res;
    }

    // 4. Map<?, ?>.forEach((k, v) -> ...)
    static void mapForEach(Map<?, ?> m) {
        m.forEach((k, v) -> {
            var x = k == m ? "" : k;
              //^ type: Object
            if (x == v) {}
        });
    }

    // 5. Function.identity()::apply assigned to raw Consumer
    @SuppressWarnings("rawtypes")
    static Consumer rawIdentityApply() {
        return Function.identity()::apply;
                      //^ type: Function<Object, Object>
    }

    // 6. UncheckedIOSpliterator-style bound method-ref with TY_VAR delegate (S extends Base<T>)
    interface IConsumer<T> { void accept(T t); }
    interface BaseSpliterator<T> { void forEachRemaining(IConsumer<? super T> action); }
    static <A> void accept(IConsumer<A> fn, A arg) {}
    static <T, S extends BaseSpliterator<T>> void uncheckedForEach(S del, Consumer<? super T> action) {
        accept(del::forEachRemaining, action::accept);
                  //^ type: IConsumer<IConsumer<? super T>>
    }

    // 7. ObjectUtils.getIfNull(tz, TimeZone::getDefault)
    static <T> T getIfNull(T object, T defaultValue) { return object != null ? object : defaultValue; }
    static <T> T getIfNull(T object, Supplier<T> defaultSupplier) {
        return object != null ? object : defaultSupplier.get();
    }
    static TimeZone defaultTz(TimeZone tz) {
        var res = getIfNull(tz, TimeZone::getDefault);
          //^ type: TimeZone
                                        //^ type: Supplier<TimeZone>
        return res;
    }

    // 8. Collections.newSetFromMap(new IdentityHashMap<>()) inside ThreadLocal.withInitial(() -> ...)
    static ThreadLocal<Set<String>> identitySetThreadLocal() {
        ThreadLocal<Set<String>> tl = ThreadLocal.withInitial(() -> Collections.newSetFromMap(new IdentityHashMap<>()));
                               //^ type: ThreadLocal<Set<String>>
        return tl;
    }

    // 9. ThreadLocal.withInitial(IdentityHashMap::new)
    static Object identityMapThreadLocal() {
        ThreadLocal<IdentityHashMap<Object, Object>> tl = ThreadLocal.withInitial(IdentityHashMap::new);
                                                                    //^ type: ThreadLocal<IdentityHashMap<Object, Object>>
        return tl;
    }

    // 10. AppendableJoiner.builder().setPrefix("a").get()
    static class AppendableJoiner<T> {
        static class Builder<T> implements Supplier<AppendableJoiner<T>> {
            Builder<T> setPrefix(CharSequence prefix) { return this; }
            @Override public AppendableJoiner<T> get() { return new AppendableJoiner<>(); }
        }
        static <T> Builder<T> builder() { return new Builder<>(); }
    }
    static void joinerTest() {
        AppendableJoiner.Builder<Object> b = AppendableJoiner.builder().setPrefix("a");
                                                                      //^ type: Builder<Object>
        AppendableJoiner<Object> j = AppendableJoiner.builder().setPrefix("a").get();
                                                                             //^ type: AppendableJoiner<Object>
        if (b == null || j == null) {}
    }
}
