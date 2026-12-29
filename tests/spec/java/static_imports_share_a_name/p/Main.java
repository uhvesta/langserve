package p;

import static q.A.conv;
import static q.B.conv;

import java.util.List;

// Two static imports bring in methods of one name, which are overloads of each other (JLS 7.5.3).
class Main {
    static void longs(List<Long> l) {}

    void ok(List<String> s, Integer i) {
        longs(conv(s));
        Integer n = conv(i);
    }

    void no() {
        longs(conv(1.5)); // ERROR
    }
}
