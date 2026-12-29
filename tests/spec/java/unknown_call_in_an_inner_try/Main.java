import java.io.IOException;

class Main {
    void yes() {
        try {
            Object o = null;
            try { o = Absent.make(1); } catch (RuntimeException e) { }
        } catch (IOException e) { }
    }

    void no() {
        try {
            Object o = null;
            try { o = "a"; } catch (RuntimeException e) { }
        } catch (IOException e) { } // ERROR never-thrown
    }
}
