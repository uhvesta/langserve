// `1.8` is release 8, whose List has no `getFirst` (commons-collections, AbstractLinkedList)
package p;

import java.util.*;

abstract class Main<E> implements List<E> {
    protected Object getFirst(int n) { return null; }
    public boolean addLast(E e) { return true; }
    public int size() { return "a"; } // ERROR a String is no int
}
