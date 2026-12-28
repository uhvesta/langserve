// Mirrors mockito ReturnsEmptyValues.java:106:
// `<T> T getArgument(int index)` compared with `==` (no target type) must resolve `T` to `Object`.
package p;

class Main {
    interface Inv {
        Object getMock();
        <T> T getArgument(int index);
    }

    int cmp(Inv inv) {
        var a = inv.getArgument(0);
          //^ type: Object
        return inv.getMock() == inv.getArgument(0) ? 0 : 1;
    }
}
