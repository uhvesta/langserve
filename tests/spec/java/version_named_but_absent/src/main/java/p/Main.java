package p;

import aid.Aid;
import lib.Box;

// The project asks for `box` 2.0, which is not at hand. The 1.0 that `aid` asks for has no `of`, and is not it.
class Main {
    int m() { return Box.of("a").size() + Aid.help(); }

    int no() { return Aid.helper(); } // ERROR unknown-member
}
