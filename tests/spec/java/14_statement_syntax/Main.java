// 14.8 only some expressions are statements, and yield is not a bare method name
class Main {
    void g(int n) {
        n + 1; // ERROR not a statement
        n++;
        (n)++;
        new Object();
        new int[1]; // ERROR not a statement
        this.yield();
        yield(); // ERROR bare call of yield
        int yield = 1;
        yield = 2;
    }

    void yield() {}
}
