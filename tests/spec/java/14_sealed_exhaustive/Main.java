// 14.11.1.1 exhaustiveness over sealed hierarchies, including generic ones
class Main {
    sealed interface Expr<T> permits Lit, Add, Neg {}
    record Lit<T>(T v) implements Expr<T> {}
    record Add<T>(Expr<T> a, Expr<T> b) implements Expr<T> {}
    non-sealed interface Neg<T> extends Expr<T> {}

    sealed interface Pair<T> {}
    record Ints(int a) implements Pair<Integer> {}
    record Strs(String s) implements Pair<String> {}

    abstract static sealed class Animal {}
    static final class Dog extends Animal {}
    static final class Cat extends Animal {}

    sealed interface I {}
    static sealed class C implements I {}
    static final class D extends C {}

    <T> int eval(Expr<T> e) {
        return switch (e) {
            case Lit<T> l -> 1;
            case Add<T> a -> 2;
            case Neg<T> n -> 3;
        };
    }

    int gadt(Pair<Integer> p) {
        return switch (p) {
            case Ints i -> i.a();
        };
    }

    int animal(Animal a) {
        return switch (a) {
            case Dog d -> 1;
            case Cat c -> 2;
        };
    }

    int partial(Animal a) {
        return switch (a) { // ERROR Cat is missing
            case Dog d -> 1;
        };
    }

    int concreteSealed(I i) {
        return switch (i) { // ERROR C itself is concrete
            case D d -> 1;
        };
    }

    int concreteOk(I i) {
        return switch (i) {
            case C c -> 1;
        };
    }

    int strs(Pair<Integer> p) {
        switch (p) {
            case Strs s -> {} // ERROR Strs cannot be a Pair<Integer>
            default -> {}
        }
        return 0;
    }
}
