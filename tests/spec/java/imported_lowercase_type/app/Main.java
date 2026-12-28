// 7.5.1, 6.5.2: a type may have any name; an imported one of a library that is not here is a type all the same
package app;

import lib.Outer.parsed_flag;

class Main {
    static String f(String s) {
        parsed_flag p = parsed_flag.parse(s);
        return p.name() + parsed_flag.parse(s).name();
    }
}
