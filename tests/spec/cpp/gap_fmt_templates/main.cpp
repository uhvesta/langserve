// Gap reproducer: fmt/format.h typedefs, fn-ptr aliases, dependent type aliases,
// constexpr array bounds, and nested conditional_t<...> with commas.
#include <cstddef>
#include <type_traits>

using std::size_t;

using ullong = unsigned long long;

struct arg_store {
  ullong desc_;
};

using grow_fun = void (*)(void *, size_t);

struct buffer {
  grow_fun grow_;
};

template <typename T> struct float_traits {
  using sig_type = T;
};

template <typename T> struct fp {
  using significand_type = typename float_traits<T>::sig_type;
  significand_type f;
};

constexpr size_t max_fill_size = 4;
struct basic_specs {
  char fill_data_[max_fill_size];
};

template <bool B, typename T, typename F>
using conditional_t = typename std::conditional<B, T, F>::type;

template <typename T, typename U> struct pair_box {};

template <typename Context, typename... Args> struct format_arg_store {
  static constexpr bool is_packed = sizeof...(Args) <= 15;
  using value_type =
      conditional_t<is_packed, pair_box<Context, int>,
                    conditional_t<sizeof...(Args) == 0, int, Context>>;
  value_type data_;
};

template <typename Char> struct generic_context {
  using char_type = Char;
  using arg_type =
      conditional_t<sizeof(Char) == 1, pair_box<Char, char>,
                    conditional_t<sizeof(Char) == 2, pair_box<Char, short>, int>>;
  arg_type arg_;
};

void use_all(arg_store &s, buffer &b, fp<ullong> &x, basic_specs &sp,
             format_arg_store<int, char, double> &fas,
             generic_context<char> &ctx) {
  (void)s.desc_;
  (void)b.grow_;
  (void)x.f;
  (void)sp.fill_data_;
  (void)fas.data_;
  (void)ctx.arg_;
}
