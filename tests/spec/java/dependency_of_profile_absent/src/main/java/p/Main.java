package p;

import lib.Box;

// The library is named in a profile and is not at hand, so its class is one that is not known.
class Main {
    int m() { return Box.of("a").size(); }

    int no() { return "a".size(); } // ERROR unknown-member
}
