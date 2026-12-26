// 8.1.5 and 9.1.3 one generic interface cannot be inherited with two parameterizations
interface I<T> { default void take(T t) {} }
interface J extends I<String> {}
interface K extends I<Integer> {}
interface L extends I<String> {}

class Good implements J, L {}
class Bad implements J, K {} // ERROR I with two different arguments
class Base implements I<String> {}
class Worse extends Base implements K {} // ERROR I<String> and I<Integer>
interface Both extends J, K {} // ERROR two parameterizations
class Raw implements I {
    public void take(Object o) {}
}

class Cmp implements Comparable<Cmp> {
    public int compareTo(Cmp c) { return 0; }
}
class Sub extends Cmp implements Comparable<Sub> {} // ERROR Comparable<Cmp> already inherited

class Missing implements Comparable<String> { // ERROR compareTo(String) is not implemented
    public int compareTo(Missing m) { return 0; }
}
