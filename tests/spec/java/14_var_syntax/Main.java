// 14.4 var is a restricted type name: not on fields, arrays, compound declarations or types
class Main {
    var field = 1; // ERROR var not allowed on a field

    void f() {
        var x = 1, y = 2; // ERROR compound declaration
        var vr[] = new int[1]; // ERROR var with brackets
        var[] wr = new int[1]; // ERROR var as array element
        int var = 3;
        var++;
    }

    class var {} // ERROR var is not a type name
}
