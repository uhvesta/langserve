#include <atomic>
#include <cstddef>
#include <vector>

template <typename T>
struct Wrapper {
    T data;
    T &lref;
    T &&rref;
    std::vector<char *> names;
    std::atomic<size_t> count;

    auto get() const noexcept -> const T & {
        return data;
    }
};

auto compute(Wrapper<int> *wp) noexcept -> int {
    int dt = wp->data;
    //           ^ type: T data
    //           ^ def: 7
    int val = wp->get();
    //            ^ type: const T &
    //            ^ type: noexcept (cannot throw)
    //            ^ def: 13
    auto &lr = wp->lref;
    //             ^ type: T &lref
    //             ^ def: 8
    auto &&rr = wp->rref;
    //              ^ type: T &&rref
    //              ^ def: 9
    auto &ns = wp->names;
    //             ^ type: std::vector<char *>
    //             ^ def: 10
    auto &ct = wp->count;
    //             ^ type: std::atomic<size_t>
    //             ^ def: 11
    (void)lr;
    (void)rr;
    (void)ns;
    (void)ct;
    return dt + val;
}

int main() {
    int x = 10;
    int y = 20;
    Wrapper<int> w{x, x, static_cast<int &&>(y), {}, {0}};
    // ^ def: 6
    return compute(&w);
    //     ^ type: noexcept (cannot throw)
    //     ^ def: 18
}
