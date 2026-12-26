// 7.3 the second file of the package
package p;

class B extends A {
    static final int SIZE = 1;

    void f() {
        B b = make();
            //^ def: p/A.java:5
        int n = count + SIZE;
        missing(); // ERROR unknown method
    }
}
