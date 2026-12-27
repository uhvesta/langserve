// 15.13, 18.5: unbound method references in Comparator chains, Collectors.toCollection/collectingAndThen, and Function<?, ?> target
package p;

import java.net.URI;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;
import java.util.stream.Stream;

class Main {
    static class Entry {
        int level() { return 0; }
        boolean isContainer() { return false; }
    }

    static Comparator<Entry> entryComparator() {
        var cmp = Comparator.comparingInt(Entry::level).reversed().thenComparing(Entry::isContainer);
          //^ type: Comparator<Entry>
        return cmp;
    }

    static LinkedHashSet<String> toLinkedSet(Stream<String> stream) {
        var res = stream.collect(Collectors.toCollection(LinkedHashSet::new));
          //^ type: LinkedHashSet<String>
        return res;
    }

    static Set<String> toUnmodifiableSet(Stream<String> stream) {
        var res = stream.collect(Collectors.collectingAndThen(Collectors.toCollection(HashSet::new), Collections::unmodifiableSet));
          //^ type: Set<String>
        return res;
    }

    static Map<Class<?>, Function<String, ?>> uriParserMap() {
        Function<String, ?> f = URI::create;
        Map<Class<?>, Function<String, ?>> m = Map.of(
                URI.class, (Function<String, ?>) URI::create,
                String.class, (Function<String, ?>) s -> s);
        var out = m;
          //^ type: Map<Class<?>, Function<String, ?>>
        if (f == null) return Map.of();
        return out;
    }
}
