// 6.3 and 16 a local declared in one switch group is in scope but unassigned in the next
class Main {
    int g(int k) {
        switch (k) {
            case 0:
                int m = 1;
                return m;
            case 1:
                return m; // ERROR in scope but not assigned
            default:
                m = 2;
                return m;
        }
    }
}
