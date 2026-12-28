// 4.12.4, 16.2.9: assigned in another case, where it is still unassigned: effectively final all the same
class Main {
    static void f(int n) {
        switch (n) {
            case 1:
                String s = "a";
                Runnable r = () -> s.length();
                break;
            case 2:
                s = "b";
                String t = "c";
                Runnable q = () -> t.concat(s);
                break;
        }
        int k = 1;
        k = 2;
        Runnable z = () -> System.out.println(k); // ERROR k is assigned twice
    }
}
