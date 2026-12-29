package p;

import static q.A.*;
import static q.B.*;

import java.util.List;

class Stars {
    static void longs(List<Long> l) {}

    void ok(List<String> s, Integer i) {
        longs(conv(s));
        Integer n = conv(i);
    }

    void no(Integer i) {
        longs(conv(i)); // ERROR
    }
}
