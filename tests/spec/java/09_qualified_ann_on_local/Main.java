// 9.7.4, 14.4: a local variable with an annotation of a qualified name
class Main {
    static class Ann {
        @interface State { }
        @interface Two { int value(); }
    }
    static int f(int n) {
        @Ann.State int a = n;
        @Ann.State final int b = a + 1;
        final @Ann.Two(3) int c = b;
        @Main.Ann.State
        String s = "x";
        @Ann.State int d;
        d = 4;
        for (@Ann.State int i = 0; i < c; i++) n += i;
        for (@Ann.State int x : new int[3]) n += x;
        switch (a) { default: return b + c + d + s.length() + n; }
                                               //^ type: String
    }
    @Ann.State static int g(@Ann.State int p) { return p; }
}
