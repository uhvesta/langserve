class Main {
    static int known() {
        int r;
        if (Integer.SIZE > Short.SIZE) r = 1;
        return r;
    }

    static int unknown(int n) {
        int r;
        if (n > Short.SIZE) r = 1;
        return r; // ERROR not-assigned
    }
}
