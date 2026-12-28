package p;

import lib.missing.Panel;

class Plain extends Part {}

// `Class<T>` says what `T` is, also when that is not at hand; the variable it goes to does not change it.
class Main {
    static <T extends Part> T find(Object in, Class<T> kind) { return null; }

    void m() {
        View v = find(null, Panel.class);
        View w = find(null, Plain.class); // ERROR type-mismatch
    }
}
