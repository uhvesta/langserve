// 14.4, 6.1: `_` where a variable may be unnamed
class Main {
    record P(int a, int b) { }
    static int f(AutoCloseable r, int[] xs, Object o) throws Exception {
        int n = 0;
        try (var _ = r) { n++; }
        try (AutoCloseable _ = r; var _ = r) { n++; } catch (RuntimeException _) { n--; }
        for (int _ : xs) n++;
        for (int i = 0, _ = n; i < 3; i++) n++;
        var _ = n++;
        int _ = n, _ = 3;
        if (o instanceof P(int a, int _)) n += a;
        if (o instanceof P(var a, _)) n += a;
        java.util.function.BiFunction<Integer, Integer, Integer> g = (_, _) -> 1;
        return n + g.apply(1, 2);
    }
    int _; // ERROR a field needs a name
}
