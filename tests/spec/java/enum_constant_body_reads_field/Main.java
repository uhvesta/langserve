// The fields of an enum are assigned by its own constructor before the body of a constant is initialised.
class Main {
    enum Kind {
        ONE(1) {
            { seen = tag + 1; }
            int twice() { return tag * 2; }
        },
        TWO(2);

        final int tag;
        int seen;

        Kind(int t) { tag = t; }

        int twice() { return 0; }
    }

    static class Base {
        final int n;
        int m;

        Base() { n = 1; }
    }

    Base b = new Base() { { m = n; } };

    static class Early {
        final int n;
        int m;

        { m = n; } // ERROR not-assigned

        Early() { n = 1; }
    }
}
