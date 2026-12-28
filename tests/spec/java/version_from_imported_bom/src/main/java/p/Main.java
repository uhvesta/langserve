package p;

import aid.Aid;
import lib.Box;

// The version of `box` stands in a pom that is imported, by way of one above it; the 1.0 that `aid` asks for has no `of`.
class Main {
    int m() { return Box.of("a").size() + Aid.help(); }

    int no() { return Box.off("a").size(); } // ERROR unknown-member
}
