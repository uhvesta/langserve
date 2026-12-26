import java.util.ArrayList;
import java.util.List;

class Main {
    static class Converter<A, B> {
        Converter<B, A> reverse;
                      //^ type: Converter<B, A>
    }

    List<?> wild;
          //^ type: List<?>
    List<? extends Number> ext;
                         //^ type: List<? extends Number>
    List<? super Integer> sup;
                        //^ type: List<? super Integer>
    char[] arr;
         //^ type: char[]

    void f(Converter<String, Integer> c) {
        Object o = c.reverse;
                   //^ type: Converter<Integer, String>
        List<String> xs = new ArrayList<>();
        Object x = xs;
                 //^ type: List<String>
    }
}
