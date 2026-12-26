// 15.11.1 static access through instances and nulls, interface constants through instances
interface C { int K = 1; }

class Holder implements C {
    static String name = "h";
    static Holder none() { return null; }
}

class Main {
    void f(Holder h) {
        String a = h.name;
        String b = none().name; // ERROR none is not in Main
        String c = Holder.none().name;
        String d = ((Holder) null).name;
        int e = h.K + Holder.K + C.K + Holder.none().K;
        h.K = 2; // ERROR constant
        int g = Holder.K.length; // ERROR int has no members
    }
}
