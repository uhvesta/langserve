// 8.5 and 9.5 member types are inherited, hidden, and can be ambiguous
interface I { class Item {} int V = 1; }
interface J { class Item {} int V = 2; }

class Base {
    static class Node { int b; }
    private static class Priv {}
}

class Sub extends Base {
    void f() {
        Node n = new Node();
        n.b = 1;
        Sub.Node m = n;
        Priv p = null; // ERROR private member type is not inherited
    }
}

class Own extends Base {
    static class Node { String s; }
    void f() {
        Node n = new Node();
      //^ def: 20
        n.s = "x";
        Base.Node b = new Base.Node();
        n = b; // ERROR different classes
    }
}

class Both implements I, J {
    Item item; // ERROR ambiguous member type
    int v = V; // ERROR ambiguous field
    I.Item fine;
    int w = I.V + J.V;
}

class Fix implements I, J {
    static class Item {}
    static final int V = 3;
    Item item = new Item();
    int v = V;
}
