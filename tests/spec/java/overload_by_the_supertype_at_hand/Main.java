import java.util.concurrent.*;

class Main {
    // Were `Task` a `Runnable` too, the call would be ambiguous.
    Future<Void> a(ScheduledExecutorService s, Task t) { return s.schedule(t, 5, TimeUnit.MILLISECONDS); }

    Future<Void> b(ScheduledExecutorService s, Runnable t) { return s.schedule(t, 5, TimeUnit.MILLISECONDS); } // ERROR type-mismatch

    Future<String> c(ScheduledExecutorService s, Task t) { return s.schedule(t, 5, TimeUnit.MILLISECONDS); } // ERROR type-mismatch
}

class Task implements Callable<Void>, Absent { public Void call() { return null; } }
