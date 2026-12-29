package old;

import lib.Box;

// The build file here names the library.
class Main {
    int m() { return new Box().size(); }

    Object no() { return new Box().off("a"); } // ERROR unknown-member
}
