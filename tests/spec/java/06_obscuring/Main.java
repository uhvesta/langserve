// 6.4.2 obscuring: a variable wins over a type of the same name, a type over a package
class Main {
    static class Tool {
        static int count = 3;
        int size = 4;
        static String label() { return "t"; }
    }

    static class Other {
        int count = 9;
    }

    void vars() {
        Other Tool = new Other();
        int c = Tool.count;
                   //^ def: 10
        String s = Tool.label(); // ERROR Tool is the variable here
        int z = Tool.size; // ERROR Other has no size
    }

    void types() {
        int c = Tool.count;
                   //^ def: 4
        String s = Tool.label();
        int String = 3;
        String t = "" + String;
        int java = 1;
        java.lang.Object o = null;
        Object p = java.lang.Math.abs(1); // ERROR java is the int variable in an expression
    }

    static int Math = 2;

    void m() {
        double d = Math.sqrt(2); // ERROR Math is the field
        double e = java.lang.Math.sqrt(2);
    }
}
