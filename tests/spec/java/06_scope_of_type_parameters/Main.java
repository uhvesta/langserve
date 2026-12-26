// 6.3 and 6.4 type parameters shadow classes and outer type parameters
class T {
    void onlyOnClass() {}
}

class Main<T> {
    T field;

    void f(T t) {
        t.onlyOnClass(); // ERROR T is the type variable here
    }

    <T extends Number> void g(T t) {
        t.intValue();
        field = t; // ERROR the method's T is not the class's T
    }

    static <String> String h(String s) {
        java.lang.String x = s; // ERROR String is a type variable
        return s;
    }

    static class Nested {
        T t; // ERROR the class type variable, unusable in a static context
    }

    <U extends V, V extends CharSequence> int forward(U u) {
        return u.length();
    }
}
