// 5.2 assignment conversion: constant expressions narrow to byte, short and char
class Main {
    static final int SMALL = 100;
    static final int LARGE = 200;
    static int notConst = 1;

    public static void main(String[] args) {
        byte a = 127;
        byte b = 128; // ERROR out of range
        byte c = SMALL + 27;
        byte d = SMALL + 28; // ERROR 128
        byte e = LARGE - 100;
        byte f = notConst; // ERROR not a constant
        final int local = 'a';
        byte g = local;
        char h = 65535;
        char i = -1; // ERROR negative
        short j = (char) 40000; // ERROR out of short range
        short k = (char) 30000;
        char l = (short) 5;
        final int blank;
        blank = 1;
        byte m = blank; // ERROR blank final is not a constant variable
        byte n = true ? 1 : 2;
        byte o = args.length > 0 ? 1 : 2; // ERROR not a constant expression, so int
        Byte p = 10;
        Character q = 10;
        Short r = SMALL;
        Byte s = 200; // ERROR out of byte range
        Integer t = (byte) 1; // ERROR byte does not box to Integer
        Long u = 1; // ERROR int does not box to Long
        long v = 1;
        Float w = 1.0; // ERROR double
        float x = 1L;
        float y = 1.0; // ERROR lossy
    }
}
