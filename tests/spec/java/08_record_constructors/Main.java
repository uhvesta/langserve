// 8.10.4 compact and canonical constructors
import java.util.*;

record Range(int lo, int hi) {
    Range {
        if (lo > hi) {
            int t = lo;
            lo = hi;
            hi = t;
        }
    }
}

record Name(List<String> parts) {
    Name {
        parts = List.copyOf(parts);
        Objects.requireNonNull(parts);
    }
    public List<String> parts() { return parts; }
}

record A(int v) {
    A {
        this.v = v; // ERROR compact constructor cannot assign the field
    }
}

record B(int v) {
    public B(int w) { this.v = w; } // ERROR parameter names must match
}

record C(int v) {
    C { return; } // ERROR compact constructor cannot return
}

record D(int v) {
    D(String s) {} // ERROR non-canonical constructor must delegate
}

record E(int v) {
    private E {} // ERROR weaker access than the record
}

public record Main(int v) {
    Main { v++; } // ERROR compact constructor weaker than public record
    record F(int v) {
        F(int v) { this.v = v * 2; }
        public long v() { return v; } // ERROR accessor type must match
    }
}
