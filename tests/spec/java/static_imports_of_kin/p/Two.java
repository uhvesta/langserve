package p;

import static q.Other.of;
import static q.Sub.of;

import java.util.List;

class Two {
    void no(List<String> s) {
        Integer i = of(s); // ERROR
    }
}
