package young;

import lib.Box;

// No build that langserve reads says what this is compiled with: hardly the library of the tool beside it.
class Main {
    int m() { return Box.of("a").size(); }

    int no() { return "a".size(); } // ERROR unknown-member
}
