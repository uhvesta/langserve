package p;

import lib.Box;

// The parent that names the library, which is not at hand, has a longer path than this module.
class Main {
    int m() { return Box.of("a").size(); }

    int no() { return "a".size(); } // ERROR unknown-member
}
