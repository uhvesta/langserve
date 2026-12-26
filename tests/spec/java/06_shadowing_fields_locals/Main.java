// 6.4 shadowing: locals, parameters and fields with one name, and what may not be redeclared
class Main {
    int x = 1;
    static String y = "s";

    void m(int x) {
        int a = x;
        int b = this.x;
        {
            String y = "l";
                 //^ type: String
            y.length();
          //^ def: 10
        }
        y.length();
      //^ def: 4
        for (int i = 0; i < 2; i++) {
            int i2 = i;
            int i = 0; // ERROR loop variable in scope
        }
        for (int i = 0; i < 2; i++) {}
        int i = 5;
        Runnable r = new Runnable() {
            int a = 7;
            public void run() {
                int b = a + x;
                          //^ def: 6
                String a = "again";
                a.length();
              //^ def: 28
            }
        };
        java.util.function.IntUnaryOperator f = a -> a; // ERROR lambda parameter redeclares local a
        java.util.function.IntUnaryOperator g = v -> {
            int b = v; // ERROR lambda body redeclares local b
            return v;
        };
        java.util.function.IntUnaryOperator h = x2 -> x2 + Main.this.x;
    }

    void redeclare(int p) {
        int p = 2; // ERROR parameter already named p
    }
}
