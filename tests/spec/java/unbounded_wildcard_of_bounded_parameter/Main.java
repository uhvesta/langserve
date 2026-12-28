import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

// A plain `?` takes every type argument, though the parameter it stands for has a bound.
class Main<T extends Main.Item> {
    static class Item {}

    static class Box<T extends Item> extends Item {}

    interface Use<T extends Item> { void on(T t); }

    static class Id<K, V> {}

    static class Key<K, P extends Item> extends Id<K, P> {}

    Use<? super Box<T>> mine;

    Use<?> any() { return mine; }

    final Map<String, List<Use<?>>> uses = new HashMap<>();

    <P extends Item> void add(Use<? super P> use) {
        uses.computeIfAbsent("", k -> new ArrayList<>()).add(use);
    }

    @SuppressWarnings("unchecked")
    static <K> Id<K, Void> cast(Key<K, ?> key) { return (Id<K, Void>) key; }

    Use<Box<T>> bad() { return mine; } // ERROR type-mismatch

    static Id<String, Void> worse(Key<String, Item> key) { return (Id<String, Void>) key; } // ERROR type-mismatch
}
