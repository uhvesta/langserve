// 14.11 old-style switch: scope across groups, constants, duplicates and fall through
class Main {
    enum Color { RED, GREEN }
    static final int TWO = 2;
    static int three = 3;

    void f(int n, String s, Color c, long l, Integer boxed, char ch) {
        switch (n) {
            case 1:
                int shared = 1;
                break;
            case TWO:
                shared = 2;
                int w = shared;
                break;
            case TWO - 1: // ERROR duplicate label 1
                break;
            case three: // ERROR not a constant
                break;
        }
        switch (s) {
            case "a", "b":
                break;
            case "a": // ERROR duplicate
                break;
            default:
        }
        switch (c) {
            case RED:
            case Color.GREEN:
                break;
        }
        switch (ch) {
            case 'a':
            case 98:
                break;
            case 70000: // ERROR not assignable to char
                break;
        }
        switch (boxed) {
            case 1 -> {}
            default -> {}
        }
        switch (n) {
            default -> {}
            case 5 -> {}
        }
        switch (n) {
            case 1 -> {}
            default -> {}
            default -> {} // ERROR duplicate default
        }
    }
}
