// Macros that nobody defines here may stand before the name of a class.
class Base {};
class A final : public Base {
 public:
  void clear_x();
//     ^ def: 21
};
class  UNUSED_MACRO B final : public Base {
 public:
  void clear_x();
//     ^ def: 22
};
class EXPORTED(api) C {
 public:
  void clear_x();
//     ^ def: 23
};
struct UNUSED_MACRO D : Base { int d; };
A a;
B b; C c;
void A::clear_x() {}
void B::clear_x() {}
void C::clear_x() {}
int use(D& v, B& w) {
//      ^ def: 18
//            ^ def: 8
  w.clear_x();
//  ^ def: 22
  return v.d;
//         ^ def: 18
}
