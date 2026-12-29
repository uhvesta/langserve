import lib.Node;

// Which methods an interface has does not depend on a type argument that is not known.
class Main {
    interface Fun<F, T> extends java.util.function.Function<F, T> {
        @Override
        T apply(F input);

        @Override
        boolean equals(Object other);
    }

    interface Two<F, T> extends java.util.function.Function<F, T> {
        T other(F input);
    }

    void m() {
        Fun<Node, String> f = n -> n.text();
        Two<Node, String> g = n -> n.text(); // ERROR
    }
}
