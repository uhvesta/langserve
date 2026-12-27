// 8.10.4.2 compact record constructor definition target
record Pair(String a, int b) {
    public Pair {
        if (b < 0) throw new IllegalArgumentException();
    }
    public Pair(String a) {
        this(a, 0);
    }
}

record Simple(int x, int y) {}

class Main {
    Pair make(String s) {
        Pair p1 = new Pair(s, 1);
                    //^ def: 3
        Pair p2 = new Pair(s);
                    //^ def: 6
        Simple sp = new Simple(1, 2);
                      //^ def: 11
        return p1;
    }
}
