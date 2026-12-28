// 7.5.3, 8.10: a member record is static without saying so
package q;

import static p.A.Pair;
import static p.A.Inner; // ERROR an inner class is not static

class Main {
    int f(Pair p) { return p.a() + new Pair(1, 2).b(); }
}
