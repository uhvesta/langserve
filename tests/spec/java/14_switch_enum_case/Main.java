class Main {
    enum State {
        READY,
        DONE
    }

    int code(State s) {
        switch (s) {
            case READY:
               //^ def: 3
               //^ type: State
                return 1;
            case DONE:
               //^ def: 4
               //^ type: State
                return 2;
            default:
                return 0;
        }
    }
}
