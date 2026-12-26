// 5.5 casting contexts: provably distinct types are rejected, interfaces mostly allowed
import java.util.*;

interface Shape {}
interface Color {}
class Plain {}
final class Sealed {}
class Impl implements Shape {}

class Main {
    public static void main(String[] args) {
        Plain p = new Plain();
        Shape s = (Shape) p;
        Shape t = (Shape) new Sealed(); // ERROR final class does not implement
        Color c = (Color) s;
        Impl im = (Impl) c;
        Plain q = (Plain) "x"; // ERROR unrelated classes
        String str = (String) p; // ERROR unrelated classes
        Integer i = (Integer) (Object) p;
        List<Integer> li = new ArrayList<>();
        List<String> ls = (List<String>) li; // ERROR provably distinct arguments
        List<?> wild = li;
        List<String> ok = (List<String>) wild;
        Object o = li;
        ArrayList<Integer> al = (ArrayList<Integer>) li;
        int[] ia = (int[]) o;
        long[] la = (long[]) ia; // ERROR primitive arrays are unrelated
        Object[] oa = (Object[]) o;
        String[] sa = (String[]) oa;
        boolean flag = (boolean) 1; // ERROR int to boolean
        int ch = (int) 'x';
        Character boxed = (char) 70;
        var r = (Runnable & Color) () -> {};
        r.run();
    }
}
