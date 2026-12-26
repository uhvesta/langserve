class Main {
    static class Box<T extends Comparable<T>> {
                                        //^ def: 2
                                        //^ type: T
        T value;
      //^ def: 2
      //^ type: T
        T get() {
            return value;
        }
    }

    static <A extends Box<B>, B extends Comparable<B>> B pick(A a, B b) {
                        //^ def: 13
                        //^ type: B
        return b;
    }
}
