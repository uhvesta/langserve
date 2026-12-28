// 8.10.4: a constructor with the components' types is the canonical one, also when nobody knows the types
import java.nio.file.Path;
import java.util.List;

record Main(Path root, List<String> names) {
    Main(Path root, List<String> names) {
        this.root = root;
        this.names = names;
    }
}

record Two(Path root, int n) {
    Two(Path root, long n) { // ERROR a long is no int
        this.root = root;
        this.n = 0;
    }
}
