package q;

import static p.Info.Own.valueOf;
import static p.Info.Size.values;

// The compiler adds `values` and `valueOf` to an enum (JLS 8.9.3); they are imported like any other.
class Main {
    p.Info.Size first() { return values()[0]; }

    p.Info.Own own() { return valueOf("ONE"); }

    String bad() { return values()[0]; } // ERROR type-mismatch
}
