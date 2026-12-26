import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import java.util.function.Function;
import java.util.stream.Stream;

class Main {
    interface A { String mA(); }
    interface B { int mB(); }
    record Item(String name) {}
    record Box<T>(T value) {}

    static <K, V> TreeMap<K, V> makeTreeMap() {
        return new TreeMap<>();
    }

    static List<String> mapNames(List<Item> items) {
        return items.stream().map(Item::name).toList();
                                      //^ type: Function<Item, String>
    }

    static Stream<String> streamArray(String[] xs) {
        return Stream.of(xs);
                    //^ type: Stream<String>
    }

    static Stream<String> ternaryStream(Stream<String> xs, Function<String, String> fn) {
        return xs.map(x -> x == null ? "null" : fn.apply(x));
                //^ type: Stream<String>
    }

    static Optional<String> ternaryTarget(boolean flag, Optional<String> a) {
        return flag ? a : Optional.empty();
                                 //^ type: Optional<String>
    }

    static Map<String, Integer> subtypeTarget() {
        Map<String, Integer> m = makeTreeMap();
                               //^ type: TreeMap<String, Integer>
        return m;
    }

    static int intersectionCast(Object o) {
        return ((A & B) o).mB();
                         //^ type: int
    }

    interface Base {}
    static class Impl implements Base {}

    static String nestedRecordPattern(Object o) {
        if (o instanceof Box(Box(var s))) {
                       //^ def: Main.java:12
            return s.toString();
        }
        return "";
    }

    static Optional<Base> switchTarget(int k) {
        return switch (k) {
            case 0 -> Optional.empty();
                             //^ type: Optional<Base>
            default -> Optional.of(new Impl());
                              //^ type: Optional<Base>
        };
    }

    static List<String> boxValues(Stream<Box<String>> xs) {
        return xs.map(Box::value).toList();
                         //^ type: Function<Box<String>, String>
    }
}
