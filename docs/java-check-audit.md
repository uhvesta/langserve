# Audit of `engine/sem/java_check.blood`

Scope: static-semantics audit of `engine/sem/java_check.blood` (base `6bcdb06d`) against the Java Language Specification (JLS), covering constant expressions (§15.29), casts (§5.5), `instanceof` (§15.20.2), switch labels/dominance/exhaustiveness (§14.11.1), narrowing primitive conversion (§5.2/§5.3), conditional typing (§15.25), compound assignment (§15.26.2), `this`/`super`/static/initializer contexts (§8.1.3, §8.3.3, §8.8.7.1, §8.9.2, §15.12.3), checked exception touchpoints (§11.2, §14.20), and record/sealed touchpoints (§8.10, §14.30).

Note on module boundaries:
- Checked-exception flow (`throws`/catch reachability, §11.2) lives in `engine/sem/java_throw.blood`, called via `q.java_effects` at `java_check.blood:3068`.
- Declaration-level record/sealed checks (`permits`, modifiers, canonical/compact constructors) live in `engine/sem/java_decl.blood`.
- Closely coupled helpers in `engine/sem/java_ex.blood` and `engine/sem/java_cover.blood` are listed separately below.

No source files were modified.

---

## Verified Real Bugs in `engine/sem/java_check.blood`

### 1. Bare `J_NAME` case labels silently skipped on non-enum reference types (wrong-accept)
- **Location:** `engine/sem/java_check.blood:2721-2749`
- **JLS:** §14.11.1 (Switch Blocks)
- **Repro:**
  ```java
  void f(String s, int nonConst) {
      switch (s) {
          case nonConst -> {}
          case undefinedName -> {}
          default -> {}
      }
  }
  ```
- **Expected:** `nonConst` rejected as non-constant / incompatible type; `undefinedName` rejected as undefined.
- **Actual:** `|| en.k == J_NAME && r == 99` enters the enum branch, skips lines 2731 and 2746 (since `enum_` is `false`), and hits `continue` at line 2749, bypassing `jc_x`, `jc_const`, type compatibility, and duplicate-label checks on `String`, `Object`, interfaces, and all other non-enum reference types.
- **Minimal fix:** Remove `|| en.k == J_NAME && r == 99` (guard only genuinely unresolved enum selector types if needed).

### 2. Equality (`==`/`!=`) accepts primitive compared to non-unboxable reference type (wrong-accept)
- **Location:** `engine/sem/java_check.blood:985-991` (line 990)
- **JLS:** §15.21, §5.1.8
- **Repro:**
  ```java
  boolean f(Object o, Number n) {
      return o == 5 || n == 0 || o == true;
  }
  ```
- **Expected:** `incomparable types` error for all three comparisons; `Object` and `Number` cannot be unboxed.
- **Actual:** When `u == 99` (not a wrapper type), line 990 checks `java_casts(p, r) == MISFIT && java_goes_j(r, p) == MISFIT`. Because `Object`/`Number`/`Comparable`/`Serializable` are supertypes of `Integer`/`Boolean`, both are `FITS` and `bad` stays `false`.
- **Minimal fix:** In the `else` branch at line 990, set `bad = true` (mixed primitive/reference `==`/`!=` is legal only when the reference unboxes to a compatible primitive).

### 3. Narrowing primitive conversion allowed in explicit-type-arg invocation context (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1775-1783`
- **JLS:** §5.3 (Invocation Contexts), §5.2
- **Repro:**
  ```java
  class C {
      <T> void m(T x) {}
      void test() { this.<Byte>m(1); }
  }
  ```
- **Expected:** Compile-time error (`int` cannot be converted to `Byte`); method invocation contexts do not permit narrowing primitive conversion even for constant expressions.
- **Actual:** Overload resolution accepts `m(T)` with `T = Integer`. `jc_call_generics` substitutes `sub_p = Byte`, sees `java_goes(Byte, int) == MISFIT`, and then sets `narrow_ok = true` (also accepting `v.k == V_WHO`).
- **Minimal fix:** Remove the `narrow_ok` fallback in `jc_call_generics` (lines 1774-1784).

### 4. `jc_fit_j` accepts `V_WHO` for narrowing primitive conversion, masked by incomplete constant folding (wrong-accept)
- **Location:** `engine/sem/java_check.blood:619-620`, `223`, `225-241`, `410`, `422`
- **JLS:** §5.2, §15.29
- **Repro:**
  ```java
  byte a = (int) 1000.5;
  byte b = '\377';
  byte c = 'é';
  byte d = (int) (1000L >>> 1);
  ```
- **Expected:** Lossy conversion errors for all four (`1000`, `255`, `233`, and `500` are outside `[-128, 127]`).
- **Actual:** `jc_as` returns `V_WHO` for `V_OTHER -> int` (line 422), `char_value` returns `V_WHO` for non-ASCII chars (line 223) and multi-digit octal / multi-`u` escapes (line 241), and `J_BIN` returns `V_WHO` for `long >>>` (line 410). Line 620 then accepts any `v.k == V_WHO`.
- **Minimal fix:** Implement multi-digit octal, multi-`u`, and UTF-8 char decoding in `char_value`, unsigned 64-bit shift in `J_BIN` (line 410), and numeric float/double tracking for integral casts in `jc_as` so only genuinely unresolvable cross-file or depth-limited constants produce `V_WHO`.

### 5. `jc_fit_j` allows narrowing primitive conversion on `b ? 10 : null` / `b ? null : 10` (wrong-accept)
- **Location:** `engine/sem/java_check.blood:553-554`
- **JLS:** §15.25.3, §5.2
- **Repro:**
  ```java
  void f(boolean b) {
      byte x = b ? 10 : null;
      Byte y = b ? null : 10;
  }
  ```
- **Expected:** Lossy conversion / incompatible types error. `b ? 10 : null` is a reference conditional expression of type `Integer`, not a constant expression; narrowing after unboxing is illegal.
- **Actual:** Lines 553-554 delegate the raw numeric arm `10` directly to `jc_fit_j(to, arm)`, which applies constant narrowing conversion to `byte`/`Byte`. (Note: `java_ex.blood:265-266` correctly types the whole expression as `Integer`.)
- **Minimal fix:** Fit against `java_goes_j(to, q.jty_boxed(y))` (and symmetric `x`) instead of recursing into the raw arm node for narrowing.

### 6. `J_CAST` on `J_COND` skips cast check of promoted numeric type (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1379-1387`
- **JLS:** §5.5, §15.25.2
- **Repro:**
  ```java
  void f(boolean b) {
      Integer i = (Integer) (b ? 1 : 2.0);
      Integer j = (Integer) (b ? Integer.valueOf(1) : Double.valueOf(2.0));
      Long l = (Long) (b ? 1L : 2.0);
  }
  ```
- **Expected:** Incompatible types errors; all three conditional expressions have primitive type `double`, which cannot be cast to `Integer` or `Long`.
- **Actual:** `java_casts(Integer, int)` and `java_casts(Long, long)` return `FITS`, causing an early `return` at line 1384 before `java_casts(to, from)` is checked.
- **Minimal fix:** Disable the per-branch early return when both arms unbox to numeric types (let line 1389 check `java_casts(to, from)` against the promoted result type).

### 7. Intersection casts `(A & B) expr` are completely unchecked (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1375`
- **JLS:** §5.5, §4.9, §15.16
- **Repro:**
  ```java
  Object f() { return (Runnable & java.io.Serializable) 42; }
  ```
- **Expected:** Incompatible types error (`int` cannot be cast to `Runnable & Serializable`).
- **Actual:** `let to = if n.x == 1 { ... } else { Ty {} }` yields an unknown target type for all intersection casts, bypassing both `jc_fit` (for lambdas/method references) and `java_casts`.
- **Minimal fix:** When `n.x > 1`, check `java_casts(bound, from)` for every bound kid `0..n.x` (and validate lambda/mref targets against the intersection's functional interface).

### 8. `instanceof` fails to reject non-reifiable array types, type variables, and parameterized outer types (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1410`, `1421`
- **JLS:** §15.20.2, §4.7
- **Repro:**
  ```java
  class C {
      <T> boolean f(Object x) {
          return (x instanceof T)
              || (x instanceof T[])
              || (x instanceof java.util.List<String>[]);
      }
      class Outer<T> { class Inner {} }
      boolean g(Object x) { return x instanceof Outer<String>.Inner; }
  }
  ```
- **Expected:** Compile-time errors for non-reifiable target types.
- **Actual:** Line 1410 checks only `to.k == TY_INST && to.args.len() > 0`, missing `TY_VAR` and array element types; line 1421 skips checks when `gt + 1 < tb` has `.`, missing parameterized enclosing types on non-static inner classes.
- **Minimal fix:** Reject `to.k == TY_VAR`, recursively unwrap array element types for the reifiability check, and check enclosing type arguments for non-static member classes.

### 9. `instanceof` parameterized-type check accepts unchecked wildcard narrowing (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1464-1483`
- **JLS:** §15.20.2, §5.5.2
- **Repro:**
  ```java
  boolean f(java.util.Collection<?> c) { return c instanceof java.util.List<String>; }
  boolean g(java.util.Collection<? extends Number> c) { return c instanceof java.util.List<Integer>; }
  ```
- **Expected:** `illegal generic type for instanceof` (unchecked conversion from `Collection<?>` to `List<String>`).
- **Actual:** Lines 1474-1479 only verify that each non-`?` type parameter of `to` is *mentioned* in `java_as(java_self(to.r), fi.r).args`, without checking that `fi`'s type arguments actually prove `to`'s. `Collection<?>` has `args.len() == 1`, so `safe` is set to `true`.
- **Minimal fix:** Substitute `to.args` into `as_from` and verify that the substituted supertype has no unchecked mismatch against `fi` (reject wildcards that do not guarantee `to`'s argument).

### 10. `jc_recpat` ignores non-record classes and unsafe generic nested patterns (wrong-accept)
- **Location:** `engine/sem/java_check.blood:846`, `872-884`
- **JLS:** §14.30.2, §15.20.2
- **Repro:**
  ```java
  record Box(Object v) {}
  boolean f(Object o) {
      return (o instanceof String(int x))
          || (o instanceof Box(java.util.List<String> ls));
  }
  ```
- **Expected:** Errors for both: `String` is not a record, and `List<String>` is an unsafe non-reifiable nested type pattern on `Object`.
- **Actual:** Line 846 silently returns `false` for non-records; lines 879-884 check `java_casts(pt, ct)` only, with no reifiability/unchecked check.
- **Minimal fix:** Emit a diagnostic at line 846 when `t.k == TY_INST` and `!q.doubt`, and reuse `J_INSTOF`'s reifiability check for nested `J_PAT` nodes.

### 11. `jc_switch` skips pattern-to-selector compatibility for primitive selectors (wrong-accept)
- **Location:** `engine/sem/java_check.blood:2695-2697`
- **JLS:** §14.11.1, §14.30.2
- **Repro:**
  ```java
  void f(int x) {
      switch (x) {
          case String s -> {}
          default -> {}
      }
  }
  ```
- **Expected:** Incompatible types error (`int` cannot be converted to `String`).
- **Actual:** `!(r < 99 && java_rank_of(on) < 99)` skips `java_casts(t, on)` for all primitive selectors; because `plain` is `false` (line 2641), line 2645 also skips rejecting the switch.
- **Minimal fix:** Remove `!(r < 99 && java_rank_of(on) < 99)` at line 2695.

### 12. `jc_switch` dominance, duplicate-label, and boxed-exhaustiveness gaps (wrong-accept)
- **Location:** `engine/sem/java_check.blood:2664-2672`, `2705`, `2746-2749`, `2752`, `2766-2784`, `2820`
- **JLS:** §14.11.1
- **Sub-issues & minimal repros:**
  - **(a) `default` before unconditional pattern (lines 2664-2672):** `switch (o) { default -> 1; case Object x -> 2; }` is accepted because `seen_pats` is only checked when visiting `default`, not when visiting an unconditional `J_PAT` after `defaults > 0`.
  - **(b) `when true` guard ignored for dominance (line 2705):** `switch (o) { case Object x when true -> 1; case String s -> 2; }` is accepted because `k.f & JF_GUARD == 0` excludes constant-`true` guards from `seen_pats` (unlike `java_cover.blood:258-261`).
  - **(c) Duplicate `case null` (line 2752):** `switch (o) { case null -> 1; case null -> 2; default -> 3; }` is accepted because `case null` executes `continue` without tracking `seen_null`.
  - **(d) Qualified enum constants (lines 2746-2749, 2766-2784):** `case E.A:` is never added to `words` (so `case A: case E.A:` and `case E.A: case E.A:` on enum or sealed/object switches miss duplicates), and line 2746 never checks that the qualified member is a `K_VARIANT` of the selector enum `on.r` (accepts `case OtherEnum.B:` and `case E.STATIC_FINAL_FIELD:`).
  - **(e) Empty switch on non-legacy boxed primitives (line 2820):** `void f(Long l) { switch (l) {} }` has `r == 4` (not `99`) and `has_const_label == false`, so it passes line 2645 and sets `fresh = false`, missing `not-exhaustive` (same for `Boolean`, `Float`, `Double`).
- **Minimal fix:** Check `defaults > 0` when an unconditional `J_PAT` is visited; push guarded patterns to `seen_pats` when `jc_const(guard)` is `V_BOOL(1)`; track `seen_null`; validate qualified enum labels belong to `on.r` and insert their constant hash into `words` (both for enum and non-enum switches); set `fresh = true` for `Long`/`Boolean`/`Float`/`Double` switches.

### 13. Constant string concatenation formats `char` constant variables and casts as decimal integers (wrong-reject / wrong-accept)
- **Location:** `engine/sem/java_check.blood:279-282`, `382-393`
- **JLS:** §15.18.1, §15.29, §14.11.1
- **Repro:**
  ```java
  final char C = 'A';
  switch (s) {
      case "x" + C -> 1;
      case "x65" -> 2;
      case "xA" -> 3;
      default -> 0;
  }
  ```
- **Expected:** Valid (no duplicate with `"x65"`); duplicate error on `"xA"`.
- **Actual:** `jc_is_char_lit` checks only literal `T_CHAR` nodes. `C` and `(char) 65` evaluate to `JV_V_INT(65)` and `jc_val_str` formats them as `"65"`, falsely rejecting `"x65"` as duplicate and missing `"xA"`.
- **Minimal fix:** Check `q.jc_ty_j(cx, mut c, kid) == JT_CHAR` (instead of only `jc_is_char_lit`) and either encode the Unicode char or fall back to `V_OTHER`.

### 14. `jc_const_in` for `J_COND` returns the selected branch without promoting to the conditional's type (spurious wrong-reject)
- **Location:** `engine/sem/java_check.blood:360-367`
- **JLS:** §15.25.2, §15.29
- **Repro:**
  ```java
  void f(int x, String s) {
      switch (x) {
          case (true ? 1 : 1.0) -> {}
          case 1 -> {}
          default -> {}
      }
      switch (s) {
          case "" + (true ? 1 : 1.0) -> {}
          case "1" -> {}
          default -> {}
      }
  }
  ```
- **Expected:** First switch rejects `true ? 1 : 1.0` as `double` (no duplicate error on `case 1`); second switch has `"1.0"` and `"1"` (distinct).
- **Actual:** `if x.v == 1 { y } else { z }` returns `JV_V_INT(1)` verbatim for `true ? 1 : 1.0`, `true ? 1 : 1L`, and `true ? 1 : "a"`, causing spurious `duplicate-label` errors and wrong string concatenation (`"1"` instead of `"1.0"`).
- **Minimal fix:** Promote the returned `JVal` to match the conditional's combined constant kind (returning `V_OTHER` when mixed with floating-point and `V_NOT` for non-primitive/non-`String` combinations).

### 15. Qualified interface `I.super` bypasses static and pre-super constructor context checks (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1217` (also `1627-1645`, `2045-2047`)
- **JLS:** §15.12.3, §8.1.3, §8.8.7.1
- **Repro:**
  ```java
  interface I { default void m() {} }
  class C implements I {
      static void f() { I.super.m(); }
  }
  ```
- **Expected:** `non-static variable super cannot be referenced from a static context`.
- **Actual:** Line 1217 skips `jd_static_boundary` when `t.r` is `K_INTERFACE`; `jc_call` checks only direct superinterface membership (lines 1629-1645); `jc_context` returns early for `J_SUPER` (line 2047).
- **Minimal fix:** Check `c.static_ || c.ctor_arg` for interface-qualified `I.super` references as well (with `jc_context` or inside the `J_SUPER` handler at line 1217).

### 16. Compound assignment and `++`/`--` mis-handle bounded type variables (wrong-accept & wrong-reject)
- **Location:** `engine/sem/java_check.blood:1313`, `1357`, `1358`
- **JLS:** §15.26.2, §15.14.2, §5.5
- **Repro:**
  ```java
  <T extends Integer> void f(T t) { t += 1; t++; }
  <T extends Boolean> void g(T t) { t &= true; }
  <T extends Object> void h(T t) { t += "a"; }
  ```
- **Expected:** `f` and `g` rejected (cannot assign `int`/`boolean` result back to type variable `T`); `h` accepted (unchecked cast `(T) (t + "a")` is permitted by §15.26.2).
- **Actual:** `jc_number_j(T)`/`jc_truth_j(T)` unwrap `T`'s upper bound, while line 1358 guards only `JK_INST` (skipping `JK_VAR`), so `f` and `g` are accepted. Line 1357 uses `java_goes_j(to, from)` instead of `java_casts`, rejecting `h` (and `<T extends CharSequence>` / `<T extends String>`).
- **Minimal fix:** Reject `JK_VAR` targets for numeric/boolean compound assignment and `++`/`--`; use `java_casts(q.jty_to(to), q.jty_to(from)) == MISFIT` at line 1357 for string concatenation `+=`.

### 17. Enum constructor/initializer allows non-constant `static final` primitive/`String` fields (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1068-1071`
- **JLS:** §8.9.2, §4.12.4
- **Repro:**
  ```java
  enum E {
      A;
      static final int X = compute();
      E() { int y = X; }
      static int compute() { return 1; }
  }
  ```
- **Expected:** `illegal reference to static field from initializer`; `X` is not a constant variable.
- **Actual:** Lines 1068-1071 set `is_const = true` solely from `S_FINAL` and primitive/`String` type, without checking whether the initializer is a constant expression (also accepts blank `static final` fields).
- **Minimal fix:** Confirm the field is initialized with a constant expression (via `c.vars` lookup and `jc_const` returning a value other than `V_NOT`) before treating it as constant.

### 18. `jc_check_num_lit` treats binary `-` after identifiers/keywords/literals as unary `-` (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1539-1540`
- **JLS:** §3.10.1
- **Repro:**
  ```java
  int f(int a) { return a - 2147483648; }
  long g(long a) { return a - 9223372036854775808L; }
  ```
- **Expected:** `integer number too large` for both; `2147483648` and `9223372036854775808L` are legal only as direct operands of unary `-`.
- **Actual:** `minus` excludes only `T_NUM`, `)`, and `]` before `-`, so `-` after `T_IDENT`, `this`, `T_STR`, `KW_TRUE`/`KW_FALSE`, or `++`/`--` sets `minus = true`.
- **Minimal fix:** Pass `minus` down from `J_UN` (when `n.x == MINUS` and `n.f & JF_BODY == 0`) instead of inspecting preceding tokens.

### 19. `J_TRY` catch clause accepts a type variable (wrong-accept)
- **Location:** `engine/sem/java_check.blood:2592-2593`
- **JLS:** §14.20
- **Repro:**
  ```java
  <T extends Exception> void f() {
      try {} catch (T e) {}
  }
  ```
- **Expected:** Compile-time error; a catch parameter type cannot be a type variable.
- **Actual:** Only `jc_opened(cx, t, "Throwable") == MISFIT` is checked, which returns `FITS` when `T extends Exception`.
- **Minimal fix:** Report an error when `t.k == TY_VAR` in the catch-type loop.

### 20. `jc_call` checks qualified `super(...)` receiver before setting `c.ctor_arg = true` (wrong-accept)
- **Location:** `engine/sem/java_check.blood:1625`, `1672-1677`
- **JLS:** §8.8.7.1
- **Repro:**
  ```java
  class O {
      class I { I() {} }
      class S extends I {
          S() { helper(this).super(); }
          O helper(S s) { return O.this; }
      }
  }
  ```
- **Expected:** `cannot reference this before supertype constructor has been called` (and `helper` cannot be called before `super()`).
- **Actual:** Receiver `rk` is checked at line 1625 before `if ctor_call { c.ctor_arg = true }` runs at line 1674.
- **Minimal fix:** Compute `ctor_call` and set `c.ctor_arg = true` before checking `rk` at line 1625 (restoring `old_ca` after `jc_args`).

---

## Coupled Helper Bugs Called by `java_check.blood`

1. **`engine/sem/java_ex.blood:780` (`java_casts`):** Returns `UNSURE` instead of `MISFIT` when `to.is_b("void")`, wrong-accepting `(void) x`.
2. **`engine/sem/java_ex.blood:840` (`java_apart`):** Compares only `a.r != b.r` for non-wildcard type arguments, ignoring nested type arguments and array types; wrong-accepts `(List<List<Integer>>) listOfListOfStrings`, `(List<long[]>) listOfIntArrays`, and matching `==`/`!=` comparisons.
3. **`engine/sem/java_ex.blood:832,835` (`java_fixed`):** Checks `S_FINAL | S_RECORD` but not `S_SEALED` permitted subtypes when rejecting impossible interface casts (§5.5).
4. **`engine/sem/java_cover.blood:270-279` (`jc_full`):** Matches qualified enum case labels only by constant hash `z.h == h`, ignoring whether the `J_FIELD` receiver refers to `on.r` (so `E2.A` can satisfy `E1.A` in exhaustiveness).
5. **`engine/sem/java_cover.blood:146` (`jp_covers`):** Calls `t.is_b("Boolean")`, which checks `TY_BUILTIN` and is always false for boxed `java.lang.Boolean` (`TY_INST`).

---

## False Alarms Checked (Confirmed Correct per JLS)

- **`Integer.MIN_VALUE / -1` and `Long.MIN_VALUE / -1` (`java_check.blood:407`):** `@overflow(wrap)` with `0 - a` and `wrap32` yields `MIN_VALUE`, and `a % -1` yields `0` (§15.17.2, §15.17.3).
- **Short-circuit `false && foo()` / `true || foo()` (`java_check.blood:372-374`):** Correctly returns `V_NOT` because §15.29 requires both operands to be constant expressions.
- **Non-static `final int F = 10;` as constant variable (`java_check.blood:328-342`):** Valid per §4.12.4; `this.F` is properly excluded at line 317 (§15.29).
- **Shift mask width for `1 << 32L` vs `1L << 32` (`java_check.blood:403,405`):** Uses left-operand kind `x.k` to mask by `31` vs `63` (§15.19).
- **Division by zero `1 / 0` vs `1.0 / 0.0` (`java_check.blood:395,404`):** `1.0 / 0.0` returns `V_OTHER`; `1 / 0` returns `V_NOT` (§15.29).
- **`jc_fit_yields_j` recursing into `J_SWITCH` (`java_check.blood:511`):** Only reached for statement-position `switch` statements (not `J_LOCAL`/`J_EXPR`/`J_YIELD`); under §14.21, a `yield` inside a `switch` statement targets the enclosing `switch` expression.
- **Unconditional `J_RECPAT` excluded from `seen_pats` conflict with `default` (`java_check.blood:2664,2716`):** Record patterns do not match `null`, so `case Box(var x) -> ...; default -> ...;` is legal (§14.11.1).
- **Nested `J_RECPAT` setting `all_uncond = false` (`java_check.blood:866`):** `case Outer(Inner(var x)):` does not dominate `case Outer(var i):` because `Outer(null)` matches the second.
- **`Byte b = 1; b += 1;` rejected while `Byte b = 1; b++;` accepted (`java_check.blood:1358-1370` vs `1305-1315`):** Matches §15.26.2 (`(Byte) int` illegal) vs §15.14.2 (explicitly narrows before boxing).
- **`Object o = ""; o += "s";` and `CharSequence cs = ""; cs += "s";` (`java_check.blood:1357`):** Valid per §15.26.2 (`E1 + E2` is `String`, assignable to `Object`/`CharSequence`).
- **Constant `int` assigned to `Byte`/`Short`/`Character` (`java_check.blood:614-622`):** Valid narrowing primitive + boxing in assignment contexts (§5.2).
- **`static int a = B; static final int B = 1;` rejected as `forward-reference` (`java_check.blood:1058-1063`):** Matches §8.3.3 (no constant-variable exception for simple-name forward references; qualified names and LHS of `=` are the exceptions, both handled).
- **`C.F = 1;` for blank `static final` field rejected (`java_check.blood:1026`):** Matches §16 / §8.3.1.2 (definite assignment tracks simple names only).
- **Unconditional type pattern in `instanceof` (`"a" instanceof Object o`, line 1408):** Valid since Java 16 (§15.20.2).
- **`case null:` after `case Object o:` (`java_check.blood:2752`):** Valid in Java 21 (§14.11.1).
- **Empty `switch (o) {}` on `Object` requiring exhaustiveness (`java_check.blood:2820`):** Matches §14.11.1 (non-legacy selector types make it an enhanced switch).
- **Boxed numeric ternary `b ? Integer.valueOf(1) : Double.valueOf(2.0)` typed as `double` (`java_ex.blood:269-276`) and same-box `Byte`/`Byte` typed as `Byte` (`java_ex.blood:267`):** Match §15.25.2.
- **`throw null;` accepted (`java_check.blood:2542`):** Valid in Java (throws `NullPointerException`).
- **Underscore rules in `jc_check_num_lit` (lines 3232-3259) and octal/text-block escapes in `jc_check_str_lit` (lines 3353-3405):** Match §3.10.1, §3.10.2, §3.10.6, and §3.10.7 for tested invalid forms.
