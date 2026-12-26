// 16.2.15 definite assignment through try, catch and finally
class Main {
    static int get() { return 1; }

    void a() {
        int v;
        try { v = get(); }
        catch (RuntimeException e) {}
        int w = v; // ERROR catch path leaves it unassigned
    }
    void b() {
        int v;
        try { v = get(); }
        catch (RuntimeException e) { return; }
        int w = v;
    }
    void c() {
        int v;
        try { get(); }
        finally { v = 1; }
        int w = v;
    }
    void d() {
        int v;
        try { v = get(); }
        finally {
            int w = v; // ERROR may not be assigned in finally
        }
    }
    void e() {
        final int v;
        try { v = get(); }
        catch (RuntimeException ex) {
            v = 0; // ERROR might already have been assigned
        }
    }
    void f() {
        int v;
        try { v = 1; }
        catch (Exception ex) {
            int w = v; // ERROR not definitely assigned in catch
            v = 2;
        }
        int z = v;
    }
    int g() {
        int v;
        label: {
            try { v = 1; break label; }
            finally { get(); }
        }
        return v;
    }
}
