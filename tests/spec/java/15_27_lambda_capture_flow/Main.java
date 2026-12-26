// 15.27.2 a lambda may neither write a captured local nor read one that changes
class Main {
    void f(int p) {
        int a = 0;
        Runnable t = () -> a++; // ERROR cannot assign a captured local
        int b = 1;
        Runnable u = () -> System.out.println(b); // ERROR b changes later
        b = 2;
        int c = 0;
        c++;
        Runnable v = () -> { int d = c; }; // ERROR c is not effectively final
        int e;
        Runnable w = () -> System.out.println(e); // ERROR not assigned before the lambda
        e = 1;
    }
}
