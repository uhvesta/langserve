// 8.1.3 and 15.27.2 captured locals must be effectively final or definitely assigned
class Main {
    void f(int q) {
        int a = 1;
        int b = 2;
        b++;
        int c;
        c = 3;
        int d;
        if (q > 0) d = 1;
        else d = 2;
        class Local {
            int ok() { return a + c + d; }
            int bad() { return b; } // ERROR b is not effectively final
            int worse() { return q; } // ERROR q is assigned later
        }
        q = 4;
        int e = 0;
        Runnable r = new Runnable() {
            public void run() {
                System.out.println(e); // ERROR e is assigned after capture
            }
        };
        e += 1;
        int g;
        g = 1;
        Runnable s = () -> System.out.println(g + a);
        for (int i = 0; i < 3; i++) {
            Runnable t = () -> System.out.println(i); // ERROR i is updated by the loop
            int j = i;
            Runnable u = () -> System.out.println(j);
        }
        for (String w : new String[0]) {
            Runnable v = () -> System.out.println(w);
        }
    }
}
