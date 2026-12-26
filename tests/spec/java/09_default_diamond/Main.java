// 9.4.1 inheriting default methods: conflicts and most-derived defaults
interface A { default String hi() { return "A"; } }
interface B extends A { @Override default String hi() { return "B"; } }
interface C extends A {}
interface D { default String hi() { return "D"; } }
interface E { String hi(); }

class Most implements C, B {
    String f() { return hi() + B.super.hi(); }
}

class Clash implements B, D {} // ERROR unrelated defaults

class Resolved implements B, D {
    public String hi() { return B.super.hi() + D.super.hi(); }
}

class AbsDefault implements A, E {} // ERROR abstract and default conflict

class Indirect implements C {
    String f() { return C.super.hi(); }
    String g() { return A.super.hi(); } // ERROR A is not a direct superinterface
}

class Redundant implements B, A {
    String g() { return A.super.hi(); } // ERROR redundant interface
}

class Base { public String hi() { return "base"; } }
class ClassWins extends Base implements A, D, E {}

interface F extends B, D {} // ERROR unrelated defaults in interface
interface G extends B, D { default String hi() { return D.super.hi(); } }
