package p;

import aid.Aid;
import lib.Box;

// The version of `box` stands in a parent from the repository, by a property that this project sets anew.
class Main {
    int m() { return Box.of("a").size() + Aid.help(); }

    int no() { return Box.off("a").size(); } // ERROR unknown-member
}
