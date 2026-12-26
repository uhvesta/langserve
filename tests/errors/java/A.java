import java.util.*;
class A {
  int n;
  int get() { return n; }
  interface I { void put(); }
  class C implements I {} // ERROR missing method
  String f(List<String> l) {
    int a = "x"; // ERROR wrong type
    get(1); // ERROR no overload
    nope(); // ERROR no such method
    l.nope(); // ERROR no such library method
    int b = l.get(0); // ERROR String to int
    l.add(5); // ERROR wrong argument
    String s = l.get(0).length(); // ERROR int to String
    throw new Exception(); // ERROR unreported
  }
  int g() { } // ERROR missing return
}
