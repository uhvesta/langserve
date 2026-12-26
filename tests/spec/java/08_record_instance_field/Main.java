// 8.10.2 a record body may not declare instance fields or instance initializers
record Bad(int a) {
    static int fine;
    static { fine = 1; }
    int extra; // ERROR instance field in record
    { fine = 2; } // ERROR instance initializer in record
}
