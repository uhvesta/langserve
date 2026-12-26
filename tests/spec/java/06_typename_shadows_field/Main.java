import java.net.URL;
import java.util.List;

class Main {
    static class Box<T> {}
    static class RawBox<E> {
        RawBox(Box<E> a, List<? extends E> b) {}
    }

    static final Box<URL> URL = new Box<>();
                   //^ type: URL

    static Class<URL> urlClass() {
        return URL.class;
             //^ type: URL
    }

    static Box<URL> urlField() {
        return URL;
             //^ type: Box<URL>
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    static RawBox<?> rawCtor(Box<?> box, List<Object> list) {
        return new RawBox(box, list);
    }
}
