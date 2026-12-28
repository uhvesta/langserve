package p;

import aid.Aid;
import lib.Box;

// Both libraries are named in the parent, which lies in the repository.
class Main {
    int m() { return Box.of("a").size() + Aid.help(); }

    int no() { return Box.off("a").size(); } // ERROR unknown-member
}
