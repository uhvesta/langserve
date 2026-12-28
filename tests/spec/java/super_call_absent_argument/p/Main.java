package p;

import lib.missing.Event;

interface Step {
    void run(String text);

    void run(Event<? extends Number> event);

    void end();
}

abstract class Half implements Step {
    @Override
    public void run(Event<? extends Number> event) {}
}

// Which `run` is meant depends on a type that is not at hand, and one of them is not abstract.
class Main extends Half {
    @Override
    public void run(String text) {}

    @Override
    public void run(Event<? extends Number> event) {
        super.run(event);
    }

    @Override
    public void end() {
        super.end(); // ERROR abstract-super
    }
}
