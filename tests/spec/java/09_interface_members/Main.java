// 9.3 and 9.4 interface fields are constants, Object methods cannot be defaulted
interface Wrong {
    default int hashCode() { return 0; } // ERROR cannot default an Object method
    boolean equals(Object o);
    String toString();
    int count = 1;
}

class Impl implements Wrong {
    void f() {
        count++; // ERROR constant
        int c = count + Wrong.count;
        hashCode();
    }
}
