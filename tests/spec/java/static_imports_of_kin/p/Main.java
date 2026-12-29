package p;

import static q.Sub.of;
import static q.Up.of;

import java.util.List;

// The method of the subclass hides that of the superclass, though both are imported.
class Main {
    void ok(List<String> s) {
        Integer i = of(s);
    }

    void no(List<String> s) {
        String t = of(s); // ERROR
    }
}
