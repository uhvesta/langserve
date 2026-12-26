// 14.30 record patterns: nesting, component inference and exhaustiveness
class Main {
    sealed interface S permits A, B {}
    record A() implements S {}
    record B() implements S {}
    record Pair(S left, S right) {}
    record Box<T>(T value) {}
    record Num(int n) {}

    int full(Pair p) {
        return switch (p) {
            case Pair(A a, A b) -> 1;
            case Pair(A a, B b) -> 2;
            case Pair(B a, S b) -> 3;
        };
    }

    int holey(Pair p) {
        return switch (p) { // ERROR Pair(B, B) is missing
            case Pair(A a, S s) -> 1;
            case Pair(B a, A b) -> 2;
        };
    }

    void f(Object o, Box<String> bs, Box<Box<String>> bbs) {
        if (bs instanceof Box(var v)) v.length();
        if (bbs instanceof Box(Box(var s)) && s.isEmpty()) {}
        if (o instanceof Num(int n) && n > 0) n++;
        if (o instanceof Num(long n)) {} // ERROR primitive pattern type must match
        if (o instanceof Num(var n, var m)) {} // ERROR wrong number of components
        if (bs instanceof Box<String>(Integer i)) {} // ERROR Integer is not a String
        switch (bbs) {
            case Box<Box<String>>(Box<String>(String s)) -> {}
        }
        switch (o) {
            case Box<?>(String s) -> {}
            case Box<?>(var other) -> {}
            default -> {}
        }
        switch (o) {
            case Box<?>(var any) -> {}
            case Box<?>(String s) -> {} // ERROR dominated
            default -> {}
        }
    }
}
