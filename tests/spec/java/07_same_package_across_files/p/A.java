// 7.3 types of one package in separate files see each other without imports
package p;

public class A {
    B make() { return new B(); }
    static int count = B.SIZE;
}
