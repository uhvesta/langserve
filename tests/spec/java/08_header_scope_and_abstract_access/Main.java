// 8.1.4 & 6.4.2 & 8.4.8.4: header scope excludes self-nested types, field shadows type param in value ctx, abstract super method + interface access
package p;

interface Builder<T> {
    T build();
}

class Outer implements Builder<Integer> {
    public Integer build() { return 0; }
    static class Builder {}
}

abstract class AbsBase {
    abstract void m();
}

interface PubI {
    void m();
}

abstract class AbsSub extends AbsBase implements PubI {}

class ConcreteBase {
    void m() {}
}

abstract class BadSub extends ConcreteBase implements PubI {} // ERROR weaker access

class FieldShadowsTParam<T> {
    private static final String T = "hello";

    static void takeString(String s) {}

    void ok() {
        takeString(T);
    }

    void bad(T x) {
        takeString(x); // ERROR T (type param) cannot be converted to String
    }
}
