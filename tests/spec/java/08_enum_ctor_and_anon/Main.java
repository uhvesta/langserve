// 8.9 enum constant constructor args & bodies, 15.9.5 anonymous class abstract & @Override
import java.util.*;

enum Prop {
    OK("home"),
    BAD(42); // ERROR int cannot be converted to String
    Prop(String key) {}
}

enum VarargEnum {
    A,
    B(A),
    C(A, B);
    VarargEnum(VarargEnum... implied) {}
}

enum AbstractEnum {
    GOOD {
        @Override int f() { return 1; }
    },
    MISSING { // ERROR does not override abstract method f
        @Override int g() { return 2; } // ERROR does not override
    };
    abstract int f();
}

abstract class Base {
    abstract void run();
}

class Main {
    void test() {
        Base ok = new Base() {
            @Override void run() {}
        };
        Base bad = new Base() { // ERROR does not override abstract method run
            @Override void walk() {} // ERROR does not override
        };
        Comparator<String> cmp = new Comparator<>() {
            @Override public int compare(String a, String b) { return a.compareTo(b); }
        };
    }
}
