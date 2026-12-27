#include "calc.hpp"

namespace calc {

int Adder::add(int x) const noexcept {
    auto sum = base + x;
    return sum;
}

double Adder::add(double x, double y) const noexcept {
    auto sum = x + y;
    return sum;
}

void Adder::risky() {
    throw "boom";
}

void Adder::guarded() throw(int) {
    throw 42;
}

int run_demo() {
    Box<int> b;
    b.value = 10;
    auto v = b.get();
    Adder a;
    a.base = 5;
    auto fn = [&](int k) -> int { return k + v; };
    return a.add(fn(1));
}

} // namespace calc
