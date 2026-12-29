package p;

import lib.Box;

// The parent is not at hand, and any library may be named there.
class Main {
    int m() { return Box.of("a").size(); }

    int no() { return "a".size(); } // ERROR unknown-member
}
