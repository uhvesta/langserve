// 4.12.4 assigning a final parameter, loop variable or enhanced-for variable
class Main {
    static final int S = 1;
    final int[] data = new int[2];

    void h() {
        for (final int i = 0; i < data.length;) {
            i++; // ERROR final loop variable
        }
        data[0] = 1;
        data[1]++;
        data = null; // ERROR final field
        S += 1; // ERROR final static
    }
}
