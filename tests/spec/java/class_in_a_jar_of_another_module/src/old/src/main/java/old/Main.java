package old;

import lib.Box;

// The `Box` of an older library, which another module's newer one replaced.
class Main {
    int m() { return new Box().size(); }

    Object no() { return new Box().off("a"); } // ERROR unknown-member
}
