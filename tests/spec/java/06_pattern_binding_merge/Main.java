// JLS 6.3.1: pattern variable merging errors and flow scoping
class Main {
    static boolean flag() { return true; }

    void badMerges(Object o1, Object o2) {
        if (!(o1 instanceof String s) && !(o2 instanceof String s)) { // ERROR illegal attempt to redefine an existing match binding
        }
        if (o1 instanceof String s || o2 instanceof String s) { // ERROR illegal attempt to redefine an existing match binding
        }
        if (flag() ? o1 instanceof String s : o2 instanceof Integer s) { // ERROR illegal attempt to redefine an existing match binding
        }
        if (o1 instanceof String s ? true : o2 instanceof Integer s) { // ERROR illegal attempt to redefine an existing match binding
        }
        if (!(o1 instanceof String s) ? o2 instanceof Integer s : true) { // ERROR illegal attempt to redefine an existing match binding
        }
        if (flag() ? !(o1 instanceof String s) : !(o2 instanceof Integer s)) { // ERROR illegal attempt to redefine an existing match binding
        }
    }

    void validUnreachableBreak(Object o1) {
        {
            do {
                while (true);
                break; // ERROR unreachable statement
            } while (!(o1 instanceof String s));
            s.length();
        }
        {
            L: while (!(o1 instanceof String s)) {
                break L;
            }
            s.length(); // ERROR cannot find symbol
        }
        {
            if (o1 instanceof String s) {
                s.length();
            }
        }
    }
}
