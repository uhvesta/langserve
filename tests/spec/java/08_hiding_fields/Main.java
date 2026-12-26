// 8.3 and 15.11 field hiding is by static type, methods dispatch dynamically
interface Consts { String ID = "c"; int ONLY = 1; }

class Base {
    String ID = "b";
    int x = 1;
    static int count;
    String who() { return ID; }
}

class Sub extends Base {
    int ID = 5;
    String x = "s";

    void f() {
        var a = ID;
          //^ type: int
        var b = super.ID;
          //^ type: String
        var c = ((Base) this).x;
          //^ type: int
        var d = x;
          //^ type: String
        x.length();
        super.x++;
        count++;
    }
}

class Amb extends Base implements Consts {
    void f() {
        int n = ONLY;
        String s = ID; // ERROR ambiguous between Base and Consts
        String t = Consts.ID;
        String u = super.ID;
        String v = ((Base) this).ID;
    }
}

class Main {
    public static void main(String[] args) {
        Base b = new Sub();
        String s = b.ID;
                   //^ def: 5
        int i = ((Sub) b).ID;
                        //^ def: 12
        int n = b.x + b.count;
        String w = b.who();
    }
}
