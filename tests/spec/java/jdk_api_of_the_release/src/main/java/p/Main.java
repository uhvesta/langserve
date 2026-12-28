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
}
