// The JDK's API is that of the release compiled for: `newFileSystem(Path, Map)` came with 13, `List.addFirst` with 21
package p;

import java.nio.file.*;
import java.util.*;

class Main {
    static void f(Path p) throws Exception {
        try (FileSystem a = FileSystems.newFileSystem(p, null)) {}
    }

    abstract static class Linked<E> implements List<E> {
        public boolean addFirst(E e) { return true; }
        public void removeLast(int n) {}
    }

    static class Own {
        Object get() { return null; }
        static void two(String s) {}
        static void two(Integer s) {}
    }

    static class Sub extends Own {
        int get() { return 1; } // ERROR of this project, whatever the release
        static void g() { two(null); } // ERROR ambiguous
    }
}
