// 11.2.3 checked exceptions in initializers must be declared by every constructor
import java.io.*;

class Main {
    static int risky() throws IOException { return 0; }

    static class AllDeclare {
        int x = risky();
        { risky(); }
        AllDeclare() throws IOException {}
        AllDeclare(int a) throws Exception {}
        AllDeclare(String s) throws IOException { this(); }
    }

    static class OneMissing {
        int x = risky(); // ERROR one constructor does not declare it
        OneMissing() throws IOException {}
        OneMissing(int a) {}
    }

    static class Default {
        { risky(); } // ERROR default constructor declares nothing
    }

    static class Stat {
        static int y = risky(); // ERROR static initializer cannot throw checked
    }

    static class Delegating {
        Delegating() throws IOException {}
        Delegating(int a) { this(); } // ERROR unreported from this()
    }

    static class Parent {
        Parent() throws IOException {}
    }

    static class Kid extends Parent {} // ERROR implicit super() throws

    static class Kid2 extends Parent {
        Kid2() throws IOException {}
    }

    void anon() throws IOException {
        new Object() {
            int z = risky();
        };
        new Parent() {};
    }
}
