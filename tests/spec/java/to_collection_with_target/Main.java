// 18.5.2: the target decides the element type of a collector's collection
import static java.util.stream.Collectors.*;

import java.util.*;
import java.util.AbstractMap.SimpleEntry;
import java.util.function.*;
import java.util.stream.*;

class Main {
    static <V> V call(Supplier<V> s) { return s.get(); }

    static Set<CharSequence> widened(Stream<String> s) {
        return s.collect(toCollection(LinkedHashSet::new));
    }

    static Set<Map.Entry<Object, Object>> entries(Stream<Object> keys) {
        return keys.map(k -> new SimpleEntry<>(k, k)).collect(Collectors.toCollection(LinkedHashSet::new));
    }

    static Map<String, List<String>> grouped(List<String> xs, Function<String, String> f) {
        Map<String, List<String>> m = xs.stream().collect(groupingBy(f, LinkedHashMap::new, toCollection(ArrayList::new)));
        return m;
    }

    static Set<CharSequence> nested(List<String> xs) {
        return call(() -> xs.stream().map(x -> { return x.trim(); }).collect(toCollection(LinkedHashSet::new)));
    }

    static Set<Integer> wrong(Stream<String> s) {
        return s.collect(toCollection(LinkedHashSet::new)); // ERROR String is not an Integer
    }
}
