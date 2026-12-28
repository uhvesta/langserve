// 15.13.1: the first parameter is an int, which has no instance methods
class Main {
    interface IntTo { String apply(int v); }
    interface ObjTo { String apply(Integer v); }
    static final IntTo A = Integer::toString;
    static final ObjTo B = Integer::toString; // ERROR toString() and toString(int) both fit
}
