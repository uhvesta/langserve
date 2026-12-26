// 8.9.3 and 8.10.3 enum and record members satisfy interface methods
interface HasName { String name(); }
interface HasId { int id(); }
interface Ordered { int ordinal(); }

enum Kind implements HasName, Ordered { X, Y }

record Item(int id, String name) implements HasName, HasId {}

record Broken(long id) implements HasId {} // ERROR accessor returns long

enum Also implements HasId { Z } // ERROR id() is missing

class Main {
    static String show(HasName n) { return n.name(); }

    void f() {
        show(Kind.X);
        show(new Item(1, "a"));
        HasName h = Kind.valueOf("Y");
        HasId i = new Item(2, "b");
        i.name(); // ERROR HasId has no name
        show(i); // ERROR HasId is not a HasName
        show((HasName) i);
    }
}
