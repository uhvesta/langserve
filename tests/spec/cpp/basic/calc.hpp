#pragma once

namespace calc {

template<typename T>
struct Box {
    T value;
    T get() const noexcept { return value; }
};

class Adder {
public:
    int base;
    int add(int x) const noexcept;
    double add(double x, double y) const noexcept;
    void risky();
    void guarded() throw(int);
};

} // namespace calc
