package p;

import lib.missing.Panel;

class ViewImpl extends Panel {}

class Plain extends Part {}

// `Class<T>` says what `T` is; the variable it goes to does not change that.
class Main {
    static <T extends Part> T find(Object in, Class<T> kind) { return null; }

    void m() {
        View v = find(null, ViewImpl.class);
        View w = find(null, Plain.class); // ERROR type-mismatch
    }
}
