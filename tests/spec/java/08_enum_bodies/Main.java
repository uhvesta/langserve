// 8.9 enum constants with class bodies, constructors and static access restrictions
import java.util.*;

enum Op {
    ADD("+") {
        int apply(int a, int b) { return a + b + extra; }
        int extra = 0;
    },
    SUB("-") {
        int apply(int a, int b) { return a - b; }
    };

    static final Map<String, Op> BY_SIGN = new HashMap<>();
    static final int LIMIT = 10;
    static int counter;
    final String sign;

    static {
        for (Op o : values()) BY_SIGN.put(o.sign, o);
    }

    Op(String sign) {
        this.sign = sign;
        int ok = LIMIT;
        counter++; // ERROR static field in enum constructor
        BY_SIGN.put(sign, this); // ERROR static field in enum constructor
    }

    abstract int apply(int a, int b);
}

enum Lazy { // ERROR constants do not implement run
    A, B;
    abstract void run();
}

class Main {
    void f(Op op) {
        int r = op.apply(1, 2);
        int e = Op.ADD.extra; // ERROR constant body members are not visible
        Op p = Op.valueOf("ADD");
        int i = p.ordinal() + p.compareTo(op) + Op.values().length;
        String n = p.name() + Op.BY_SIGN.get("+").sign;
        new Op("*"); // ERROR enums cannot be instantiated
        Enum<Op> en = p;
        Comparable<Op> c = p;
        p.sign = "x"; // ERROR final field
        EnumSet<Op> set = EnumSet.of(Op.ADD, Op.SUB);
    }
}
