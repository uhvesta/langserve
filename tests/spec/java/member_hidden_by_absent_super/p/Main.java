package p;

import lib.missing.Node;

// What a class inherits from one that is not at hand comes before what the classes around it have.
class Main {
    Integer project;

    Integer value() { return 1; }

    void report(int code) {}

    static class Tree extends Node {
        Object use() {
            report(this, "");
            String s = value();
            return new Object() { @Override public String toString() { return project; } };
        }

        Object copy(Tree t) { return t.clone(); }
    }

    static class Known {
        Object bad() { return project; } // ERROR static-context
    }

    class Inner {
        void bad() { report(this, ""); } // ERROR wrong-arguments

        String worse() { return value(); } // ERROR type-mismatch
    }

    Object copy(Known k) { return k.clone(); } // ERROR
}
