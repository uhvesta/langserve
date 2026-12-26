// 16 definite assignment of locals through branches, loops and boolean operators
class Main {
    void a(boolean x) {
        int v;
        if (x) v = 1;
        int w = v; // ERROR might not have been initialized
    }
    void b(boolean x) {
        int v;
        if (x && (v = 1) > 0) { int w = v; }
        int z = v; // ERROR not assigned when x is false
    }
    void c(boolean x) {
        int v;
        if (x || (v = 1) > 0) {
            int w = v; // ERROR not assigned when x is true
        } else {
            int u = v;
        }
    }
    void d(boolean x) {
        int v;
        if (!(x && (v = 2) > 1)) return;
        int w = v;
    }
    void e() {
        int v;
        while (true) { v = 1; break; }
        int w = v;
    }
    void f(boolean x) {
        int v;
        while (x) v = 1;
        int w = v; // ERROR loop may not run
    }
    void g() {
        int v;
        if (false) { int w = v; }
        int k;
        if (true) k = 1;
        int m = k; // ERROR if statements ignore constant conditions
    }
    void h() {
        int k;
        while (false) {} 
        boolean t = true ? (k = 1) > 0 : false;
        int m = k;
    }
    void i(int n) {
        int v;
        switch (n) {
            case 1 -> v = 1;
            case 2 -> throw new RuntimeException();
            default -> v = 3;
        }
        int w = v;
        int u;
        switch (n) {
            case 1 -> u = 1;
        }
        int q = u; // ERROR no default
    }
    void j(boolean x) {
        int v;
        v++; // ERROR not initialized
        String s;
        s += "a"; // ERROR not initialized
    }
}
