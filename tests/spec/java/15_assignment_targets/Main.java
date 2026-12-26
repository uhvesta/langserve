// 15.26 assignment operators: what can be assigned and the type of the result
class Main {
    int[] arr = new int[2];
    String[] names = new String[2];
    static final int[] CONST = {1};

    void f(Integer boxed, char c, short s) {
        arr[0] = c;
        arr[1] += 2.5;
        names[0] += 1;
        names[1] -= "x"; // ERROR minus on String
        CONST[0]++;
        c += 1;
        c = c + 1; // ERROR int to char
        s <<= 3;
        s >>>= 40L;
        boxed >>= 1;
        int a, b, d;
        a = b = d = 3;
        long w = a = 4;
        int e = w = 5; // ERROR long result
        (a) = 6;
        a + 0 = 1; // ERROR not a variable
        f(boxed, c, s) = 1; // ERROR not a variable
        this = null; // ERROR cannot assign this
    }
}
