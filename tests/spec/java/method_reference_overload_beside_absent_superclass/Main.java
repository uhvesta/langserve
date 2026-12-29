import java.util.concurrent.Callable;

class Main extends Absent {
    private Post p;

    void stop() { p.post(this::end); }

    void stop2() { p.post(this::count); } // ERROR unreported-exception

    private void end() { }

    private int count() { return 1; }
}

abstract class Post {
    final void post(Runnable r) { }

    abstract <V> V post(Callable<V> c) throws Exception;
}
