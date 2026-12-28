import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Map;

// What `<>` stands for in an argument is not settled by the bound of the method's type parameter.
class Main {
    static <T extends Comparable<? super T>> List<T> sorted(Collection<? extends T> c) { return null; }

    void each(Map<Integer, String> names) {
        for (String s : sorted(new HashSet<>(names.values()))) {}
        var all = sorted(new HashSet<>(names.values()));
//          ^ type: List<String>
        for (Integer i : sorted(new HashSet<>(names.values()))) {} // ERROR type-mismatch
    }
}
