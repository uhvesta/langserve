// 8.4.8 overriding: covariant returns, primitive returns exact, unchecked return conversion
import java.util.*;

class Base {
    Number num() { return 1; }
    int prim() { return 1; }
    List<String> strings() { return null; }
    Object[] array() { return null; }
    void none() {}
    Object boxed() { return null; }
    List raw() { return null; }
    <T> T gen() { return null; }
    <T extends Number> List<T> nums() { return null; }
}

class Good extends Base {
    @Override Integer num() { return 2; }
    @Override ArrayList<String> strings() { return null; }
    @Override String[] array() { return null; }
    @Override int[] boxed() { return null; }
    @Override List<Integer> raw() { return null; }
    @Override <U> U gen() { return null; }
    @Override <S extends Number> ArrayList<S> nums() { return null; }

    void use() {
        Integer i = num();
        String[] a = array();
        String s = gen();
        ArrayList<Long> l = nums();
    }
}

class Bad extends Base {
    Object num() { return 1; } // ERROR Object is not a subtype of Number
    long prim() { return 1; } // ERROR primitive return must be identical
    List<Integer> strings() { return null; } // ERROR List<Integer> is not List<String>
    int none() { return 0; } // ERROR void cannot become int
}
