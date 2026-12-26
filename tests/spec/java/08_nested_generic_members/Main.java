// 8.1.3 and 4.5 member types of generic classes: Outer<String>.Inner and static nesting
class Outer<T> {
    T item;

    class Inner {
        T get() { return item; }
        class Deeper<U> {
            U u;
            T t;
        }
    }

    static class Stat<S> {
        S s;
    }

    Inner make() { return new Inner(); }
}

class Main {
    void f() {
        Outer<String> o = new Outer<>();
        Outer<String>.Inner in = o.make();
        var a = in.get();
          //^ type: String
        Outer<Integer>.Inner bad = o.make(); // ERROR different outer argument
        Outer<String>.Inner.Deeper<Long> d = in.new Deeper<>();
        String s = d.t;
        Long l = d.u;
        Outer.Stat<Integer> st = new Outer.Stat<>();
        Outer<String>.Stat<Integer> x = null; // ERROR static member of a parameterized type
        Outer<String>.Deeper y = null; // ERROR no such member
        Outer.Inner raw = in;
        Object r = raw.get();
        String z = raw.get(); // ERROR raw outer erases T
    }
}
