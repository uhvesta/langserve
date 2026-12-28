package p;

import lib.missing.*;
import q.Frame;

class Main {
    static void f(Frame a, HttpRequest r) {
        a.service(r);
    }

    static void g(q.Whole w) {
        w.own(1); // ERROR nothing is unknown here
    }
}
