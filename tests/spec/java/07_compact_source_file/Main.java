// 7.3: a compact source file: fields and methods outside a class
String greeting = "hi";

int twice(int n) { return n * 2; }

int twice(String s) throws java.io.IOException { return s.length(); }

<T> T same(T t) { return t; }

class Beside {
    int n = 1;
}

void main() {
    var x = twice(3);
      //^ type: int
    var s = same(greeting);
      //^ type: String
    var u = greeting;
      //^ type: String
          //^ def: 2
    java.util.function.Function<Integer, Integer> f = n -> twice(n);
    f.apply(x);
    greeting.length();
    class Local {
        void f() {
            main();
          //^ def: 14
            twice(greeting.length());
          //^ def: 4
        }
    }
    new Local().f();
}
