// 3.10.2: an `f` after the exponent of a hexadecimal floating-point literal
class Main {
    static final float A = 0x1.0p-126f;
    static final float B = 0x0.000002P-126F;
    static final double C = 0x1.0p-3d;
    static final int D = 0x1f;
    static float g() {
        var x = 0x1p3f;
          //^ type: float
        var y = 0x1.8p1;
          //^ type: double
        return 0x1.0p3; // ERROR double is not a float
    }
}
