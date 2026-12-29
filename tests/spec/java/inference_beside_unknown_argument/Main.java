import lib.Bag;

import java.util.List;
import java.util.Set;
import java.util.stream.Stream;

// What the known argument gives is only the least the element type can be.
class Main {
    interface Named {}

    interface Nested extends Named {
        Named parent();
    }

    static final class Field implements Named {}

    void ok(Bag<Named> all, Set<Field> some) {
        Stream.concat(all.stream(), some.stream()).map(f -> f instanceof Nested ? ((Nested) f).parent() : f).toList();
    }

    void no(List<Field> all, Set<Field> some) {
        Stream.concat(all.stream(), some.stream()).map(f -> ((Nested) f).parent()).toList(); // ERROR
    }
}
