class Main {
    final int v;

    Main(int x) {
        (this).v = x;
        if (v > 1) { }
    }

    Main(Main o) {
        int w = v; // ERROR not-assigned
        (this).v = o.v;
    }
}
