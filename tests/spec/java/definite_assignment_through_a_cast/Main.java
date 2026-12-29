class Main {
    static int both(boolean b) {
        int r;
        if ((boolean) (b && (r = 1) > 0)) return r;
        return 0;
    }

    static int either(boolean b) {
        int r;
        if ((boolean) (b || (r = 1) > 0)) return r; // ERROR not-assigned
        return 0;
    }
}
