import java.util.WeakHashMap;

// WeakHashMap has a private Entry, where the search up that line ends: the Entry of Map, further up, is not reached and
// the class around is the one that is meant.
class Main {
    static class Entry<T> {
        T value;
    }

    static class Cache extends WeakHashMap<String, Entry<?>> {
        Entry<String> one;

        Entry<String, String> two; // ERROR
    }

    static class Plain extends java.util.AbstractMap<String, String> {
        Entry<String, String> own;

        @Override
        public java.util.Set<Entry<String, String>> entrySet() { return null; }
    }
}
