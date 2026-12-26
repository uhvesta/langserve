// 8.10.3 explicit @Override on record component accessor & 4.3.2 array.getClass() typing
package p;

import java.util.List;

record Box(List<String> items) {
    @Override
    public List<String> items() {
        return List.copyOf(items);
    }

    @Override // ERROR not a record component or supertype method
    public int bogus() {
        return 0;
    }
}

class Main {
    static <T> T decode(Class<T> cls) {
        return null;
    }

    void f(Box b) {
        List<String> xs = b.items();
        String[] arr = {"a", "b"};
        String[] copy = decode(arr.getClass());
        int n = copy.length + xs.size();
          //^ type: int
    }
}
