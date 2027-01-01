# `engine/sem/java_over.blood` Overload-Resolution Audit

Base commit: `6bcdb06d` (checked against `fix/3e3-ls-scaling2-chain-check` so its `can_ambig_cross_parent` `pmax` keying fix is not duplicated; that helper is not present on `6bcdb06d`).

Scope: JLS §15.12.2 (phases, applicability, most-specific selection), §15.12.3, §18.5.1–2, §15.13.1–2, §15.27.1–3, and §8.4.8.1 as implemented in `engine/sem/java_over.blood` (both the `Ty` path and its mirrored `JPool` `_j` path) and the direct helpers it calls (`engine/sem/java_ex.blood`, `engine/sem/java.blood`).

---

## Verified Bugs

### 1. Same-class shortcut ignores type arguments/wildcards and specificity allows unchecked conversion

- **Where:** `engine/sem/java_over.blood:1361` (`java_nearer`), `engine/sem/java_over.blood:1873` (`java_nearer_j`); interaction with `engine/sem/java_over.blood:1383` / `1894` and `engine/sem/java_ex.blood:591-592,611-612` (`java_below`).
- **JLS rule:** §15.12.2.5 / §18.5.4 (most-specific testing uses strict subtyping *without* unchecked conversion; parameterized types with the same class symbol are not equal when their type arguments or wildcard flags differ).
- **Minimal Java repro:**
  ```java
  import java.util.*;
  class C {
      static int f(String a, List<String> b) { return 1; }
      static int f(Object a, List<Integer> b) { return 2; }
      static int g(String a, List<?> b) { return 1; }
      static int g(Object a, List<String> b) { return 2; }
      static int h(String a, List b) { return 1; }
      static int h(Object a, List<String> b) { return 2; }
      static void test(List<String> xs) {
          f("hi", null); // ambiguous: List<String> </: List<Integer>
          g("hi", xs);   // ambiguous: List<?> </: List<String>
          h("hi", xs);   // ambiguous: raw List </: List<String> (unchecked not allowed in §15.12.2.5)
      }
  }
  ```
- **Expected vs actual:** All three calls should be `PICK_AMBIG`. Because `java_nearer:1361` skips any non-array pair with `s.k == t.k && s.r == t.r && s.name == t.name` (and `java_nearer_j:1873` skips any `sn.k == JK_INST && sn.file == tn.file && sn.sym == tn.sym`), the second parameter is ignored and the first overload wins with `PICK_SURE`. Even after removing the shortcut, `java_below:592,612` returns `FITS` for `raw List -> List<String>`, so `h("hi", xs)` still picks `h(String, List)` unless specificity forbids unchecked conversion.
- **Minimal fix:**
  - In `java_nearer:1361`, restrict the shortcut to unparameterized identical types (`s.args.len() == 0 && t.args.len() == 0 && s.w == t.w`).
  - In `java_nearer_j:1873`, only skip when `s == t` (drop the `sn.k == JK_INST && sn.file == tn.file && sn.sym == tn.sym` branch).
  - Thread a `no_unchecked` flag into the specificity call at `1383` / `1894` (and into `java_below:592,612`) so `from.args.len() == 0 && to.args.len() > 0` returns `MISFIT` during §15.12.2.5 comparison.

### 2. Inexact method references participate in functional-interface return-type tie-breaking

- **Where:** `engine/sem/java_over.blood:1363` (`java_nearer`), `engine/sem/java_over.blood:1875` (`java_nearer_j`).
- **JLS rule:** §15.12.2.5 (only explicitly typed lambdas and *exact* method references per §15.13.1 are pertinent to functional-interface specificity).
- **Minimal Java repro:**
  ```java
  interface A { String f(String s); }
  interface B { Object f(String s); }
  interface C { void f(String s); }
  class T {
      static String m(String s) { return s; }
      static String m(int x) { return ""; } // overloaded => T::m is inexact
      static int call(A a) { return 1; }
      static int call(B b) { return 2; }
      static int call2(A a) { return 1; }
      static int call2(C c) { return 2; }
      void test() {
          call(T::m);  // ambiguous
          call2(T::m); // ambiguous
      }
  }
  ```
- **Expected vs actual:** Both calls are `PICK_AMBIG` because `T::m` is inexact (`a.v[k].gives` is unknown / `JT_UNK`, as set at `java_over.blood:229`). Line `1363` only checks `a.v[k].shape == ARG_LAMBDA && !a.v[k].explicit`, so it compares `A` vs `B` / `C` return types and picks `call(A)` / `call2(A)` with `PICK_SURE`.
- **Minimal fix:**
  - At `java_over.blood:1363`:
    `if (a.v[k].shape == ARG_LAMBDA && !a.v[k].explicit) || (a.v[k].shape == ARG_METHOD && !a.v[k].gives.known()) { return false }`
  - At `java_over.blood:1875`: same check using `aj[k].gives == JT_UNK`.

### 3. Functional-interface specificity omits SAM substitution, mis-handles `TY_VAR` return types, and skips parameter equality

- **Where:** `engine/sem/java_over.blood:1365-1380` (`java_nearer`), `engine/sem/java_over.blood:1877-1891` (`java_nearer_j`).
- **JLS rule:** §15.12.2.5 (for two unrelated functional interfaces `S` and `T` targeted by an explicitly typed lambda or exact method reference, the descriptor parameter types must be the same, `U_i == V_i`, and the substituted descriptor return types `R1`, `R2` are compared).
- **Minimal Java repros:**
  ```java
  // (a)+(b) Unsubstituted return type + unconditional `v.k == TY_VAR`:
  interface Gen<R> { R get(); }
  interface RetObj { Object get(); }
  class T1 {
      static int call(Gen<String> a) { return 1; }
      static int call(RetObj b) { return 2; }
      void test() { call(() -> "x"); } // expected: call(Gen<String>)
  }

  // (c) Differing SAM parameter types with exact method ref:
  interface FS { String f(String s); }
  interface FO { Object f(Object s); }
  class T2 {
      static String id(Object o) { return ""; } // exact method ref
      static int call(FS a) { return 1; }
      static int call(FO b) { return 2; }
      void test() { call(T2::id); } // expected: ambiguous (String != Object)
  }
  ```
- **Expected vs actual:**
  - `T1`: `java_sig(x.r)` returns raw unsubstituted `TY_VAR R` instead of substituting `x.args` (`String`). Line `1379` then evaluates `java_nearer(Gen<String>, RetObj)` as `false` (`u.k == TY_VAR`) and `java_nearer(RetObj, Gen<String>)` as `true` (`v.k == TY_VAR`), inverting the winner to `call(RetObj)` with `PICK_SURE`.
  - `T2`: `T2::id` fits both `FS` and `FO` (`java_mref_cand_fits:2522`). Because descriptor parameter types are never compared, `String <: Object` on the return type wrongly picks `call(FS)` with `PICK_SURE`.
- **Minimal fix:**
  - Substitute `x.args` / `y.args` into both descriptor parameters and return types (matching the `java_sam` contract already used at `java_over.blood:1020-1021` and `1200-1201,1211-1212`).
  - Verify `xp.len() == yp.len()` and `java_same(xp[i], yp[i]) == FITS` for all parameter positions before comparing return types.
  - Remove the unconditional `v.k == TY_VAR` shortcut at `1379` / `1890` (only treat `v` as more general if it is a free inference variable of `t` with compatible bounds, per §18.5.4).

### 4. Varargs-to-varargs specificity stops at `max(p_len, n)` instead of `max(p_len, d_len, n)`

- **Where:** `engine/sem/java_over.blood:1356` (`java_nearer`), `engine/sem/java_over.blood:1866` (`java_nearer_j`).
- **JLS rule:** §15.12.2.5 (when comparing two variable-arity methods `m1` with `p_len` parameters and `m2` with `d_len` parameters, all expanded positions `0..max(p_len, d_len)` must be compared; with `n > max`, `n` is covered identically by both trailing element types).
- **Minimal Java repro:**
  ```java
  class Base {
      static int f(Object a, Object... b) { return 1; }
  }
  class Sub extends Base {
      static int f(Object a, Object b, String... c) { return 2; }
      static void test() { f("x", "y"); } // expected: Sub.f (String <: Object at position 2)
  }
  ```
- **Expected vs actual:** `Sub.f` is strictly more specific than `Base.f`. In phase 2 (`spread == true`, `n = 2`), `java_nearer(Base.f, Sub.f)` sets `m = if spread && 2 > 2 { 2 } else { 2 } = 2`, checking only `k = 0, 1` (`Object, Object`) and skipping `k = 2` (`Object` vs `String`), so it wrongly returns `true`. Combined with Bug #5 (cross-parent), `Sub.f` is not selected cleanly; if `Base.f` appears before `Sub.f` in `fit`, `Base.f` wins with `PICK_SURE`, and in the same class both appear mutually nearer and yield `PICK_AMBIG`.
- **Minimal fix:** At `1356` and `1866`:
  ```blood
  let m = n
  if spread {
      if p_len > m { m = p_len }
      if d_len > m { m = d_len }
  }
  ```

### 5. Abstract-vs-concrete and mutual-`java_nearer` tie-breaking is restricted to same-parent pairs

- **Where:** `engine/sem/java_over.blood:1045-1049` (`java_choose_in`), `engine/sem/java_over.blood:2130-2134` (`java_choose_j_in`).
- **JLS rule:** §15.12.2.5 (among all maximally specific applicable methods, regardless of declaring class: if exactly one is non-abstract it wins; otherwise the call is ambiguous).
- **Minimal Java repros:**
  ```java
  // (a) Abstract method in subclass vs concrete method in superclass:
  interface MyVoid { void go(); }
  abstract class Base {
      void f(MyVoid r) {}
  }
  abstract class Sub extends Base {
      abstract void f(Runnable r);
      void test() { f(() -> {}); } // expected: Base.f(MyVoid) (unique concrete method)
  }

  // (b) Two concrete mutually-nearer varargs methods across superclass/subclass:
  class B2 { static int f(Object... a) { return 1; } }
  class S2 extends B2 {
      static int f(Object a, Object... b) { return 2; }
      static void test() { f("x", "y"); } // expected: ambiguous
  }
  ```
- **Expected vs actual:** `java_cands` places `Sub` before `Base`. Because line `1045` requires `ri.file == rj.file && pi == q.w.x.sym(rj).parent`, cross-parent pairs bypass the mutual-`java_nearer` and abstract-vs-concrete check entirely, silently returning the first candidate in `fit` (`Sub.f` abstract in (a), `S2.f` in (b)) with `PICK_SURE`.
- **Minimal fix:** Remove the `ri.file == rj.file && pi == q.w.x.sym(rj).parent` restriction at `1045` / `2130` (keeping the static-import check handled carefully per Bug #6).

### 6. Static-import ambiguity returns early before checking a third more-specific candidate

- **Where:** `engine/sem/java_over.blood:1050-1053` (`java_choose_in`), `engine/sem/java_over.blood:2135-2137` (`java_choose_j_in`).
- **JLS rule:** §15.12.2.5 (ambiguity applies only among *maximally specific* candidates; a dominated pair cannot make the call ambiguous).
- **Minimal Java repro:**
  ```java
  // A.java: public class A { public static void f(Object o) {} }
  // B.java: public class B { public static void f(Object o) {} }
  // C.java: public class C { public static void f(String s) {} }
  import static A.f;
  import static B.f;
  import static C.f;
  class Test {
      void g() { f("hello"); } // expected: C.f(String)
  }
  ```
- **Expected vs actual:** `fit = [A.f, B.f, C.f]`. On outer iteration `i = 0` (`A.f`) and inner `j = 1` (`B.f`), line `1050` sees two static methods with `java_same_params` and immediately returns `(0, PICK_AMBIG)` before `C.f(String)` is ever checked. (Line `1050` exists because `can_ambig` at `1125` disables ambiguity for different-parent `java_same_params` pairs to avoid false errors from unmerged overrides.)
- **Minimal fix:** Record the static-pair conflict instead of returning inside the inner loop; only return `PICK_AMBIG` if no candidate in `fit` strictly dominates both `i` and `j` (or handle the static-import case in the `maximal` check at `1125`).

### 7. Override merging ignores `String[]` overriding `String...` (`pmax` mismatch)

- **Where:** `engine/sem/java_over.blood:617` (`java_merge`), `engine/sem/java_over.blood:1597` (`java_merge_j`).
- **JLS rule:** §8.4.8.1 / §15.12.2 (a fixed-arity `f(String[])` overrides a variable-arity `f(String...)` with the same erased signature, so the overridden varargs declaration is not inherited as a member of the subclass).
- **Minimal Java repro:**
  ```java
  interface I { void f(String... s); }
  class C implements I { public void f(String[] s) {} }
  class T {
      void g(C c) { c.f("a", "b"); } // expected: compile error (no applicable method)
  }
  ```
- **Expected vs actual:** `z.pmax` (`1`) != `y.pmax` (`255`), so `java_merge` skips the pair and leaves `I.f(String...)` in `cs`. In phase 2, `c.f("a", "b")` resolves to `I.f(String...)` with `PICK_SURE`. *(Distinct from `fix/3e3-ls-scaling2-chain-check`, which fixed `pair(y.pmax, meta)` in `can_ambig_cross_parent`.)*
- **Minimal fix:** Allow `java_merge` / `java_merge_j` to compare candidates when `z.pmax == y.pmax` **or** one is `255` and the other equals the fixed param count (matching `java_same_params`, since both have the same erased array parameter type).

### 8. Narrowing return check matches `boolean` (rank 0) and is missing from `java_choose_in` / `java_choose_j_in`

- **Where:** `engine/sem/java_over.blood:1215` (`java_takes`), `engine/sem/java_over.blood:2540` (`java_mref_cand_fits`); missing at `1023` (`java_choose_in`) and `2109` (`java_choose_j_in`).
- **JLS rule:** §15.27.3 / §15.13.2 / §5.2 (narrowing primitive conversion applies only to compile-time constant `int`/`short`/`byte`/`char` expressions assigned to `byte`/`short`/`char`, never to `boolean`).
- **Minimal Java repros:**
  ```java
  import java.util.function.*;
  class C {
      static int getInt() { return 42; }
      static int f1(BooleanSupplier bs) { return 1; }
      static int f2(ByteSupplier bs) { return 1; }    // interface ByteSupplier { byte get(); }
      static int f2(CharSupplier cs) { return 2; }    // interface CharSupplier { char get(); }
      void test() {
          f1(() -> 1);   // expected: PICK_NONE (int incompatible with boolean)
          f1(C::getInt); // expected: PICK_NONE (int incompatible with boolean)
          f2(() -> 1);   // expected: ambiguous (1 fits both byte and char)
      }
  }
  ```
- **Expected vs actual:**
  - `java_rank_of` (`engine/sem/java_ex.blood:172`) returns `0` for `boolean`, so `java_rank_of(q.java_unboxed(ret)) <= 2` is `true` for `boolean` (and ignores whether the expression is a compile-time constant in range). Single-candidate calls `f1(() -> 1)` and `f1(C::getInt)` wrongly return `PICK_SURE` instead of `PICK_NONE`.
  - When `fit.len() > 1`, lines `1023` / `2109` omit `narrow_ok` altogether, so `while j < fit.len() && fit.len() > 1` drops the first narrowing candidate (`ByteSupplier`) and picks the second (`CharSupplier`) by declaration order.
- **Minimal fix:** Tighten `narrow_ok` at `1215` and `2540` to `let rr = java_rank_of(q.java_unboxed(ret)); rr >= 1 && rr <= 2` (and ideally check constant-in-range, especially excluding method references since a method call is never a constant expression per §15.29), and either share the same predicate or avoid dropping constant-narrowing lambdas at `1023` / `2109`.

### 9. `java_takes_var` / `java_takes_var_j` strip type arguments from type-parameter upper bounds

- **Where:** `engine/sem/java_over.blood:1305` (`java_takes_var`), `engine/sem/java_over.blood:1770` (`java_takes_var_j`).
- **JLS rule:** §15.12.2.2 / §18.5.1 (a generic method is applicable only if inferred type arguments satisfy the parameterized bounds of its type parameters).
- **Minimal Java repro:**
  ```java
  import java.util.*;
  class C {
      static <T extends List<String>> int f(T x) { return 1; }
      static int f(Object x) { return 2; }
      static void test(List<Integer> xs) {
          f(xs); // expected: f(Object) (List<Integer> </: List<String>)
      }
  }
  ```
- **Expected vs actual:** `java_takes_var` checks `java_goes(Ty { k: TY_INST, r: b.r }, v)` (raw `List`), which accepts `List<Integer>`. Then `f(T)` beats `f(Object)` with `PICK_SURE`.
- **Minimal fix:** Pass `b` (with non-self type arguments retained, only stripping recursive bounds referencing `p`'s own declaring method/class) instead of raw `Ty { k: TY_INST, r: b.r }`.

### 10. `java_exact` / `java_exact_j` returns `PICK_SURE` without checking other exact sure candidates

- **Where:** `engine/sem/java_over.blood:1030,823-832` (`java_choose_in`, `java_exact`), `engine/sem/java_over.blood:2115,1849-1862` (`java_choose_j_in`, `java_exact_j`).
- **JLS rule:** §15.12.2.5 (an exact match still must not beat an equally exact sibling overload).
- **Minimal Java repro:**
  ```java
  // A.java: public class A { public static void f(String s, String t) {} }
  // B.java: public class B { public static void f(String s, String t) {} }
  // C.java: public class C { public static void f(String s, Unknown t) {} } // UNSURE => maybe = true
  import static A.f;
  import static B.f;
  import static C.f;
  class Test {
      void g() { f("a", "b"); } // expected: ambiguous (A.f vs B.f)
  }
  ```
- **Expected vs actual:** `maybe` is `true` due to `C.f`. `java_exact` for `A.f` matches `String == String` on every argument (line `828`) and line `1030` immediately returns `(0, PICK_SURE)`, silently selecting `A.f` over `B.f`.
- **Minimal fix:** Only return `(i, PICK_SURE)` if `i` is the unique candidate in `fit` satisfying `!is_unsure[i] && java_exact(...)`.

### 11. `maybe` is not recomputed after wildcard-conflict or lambda-return filtering

- **Where:** `engine/sem/java_over.blood:963,1026` (`java_choose_in`), `engine/sem/java_over.blood:2050,2112` (`java_choose_j_in`).
- **JLS rule:** §15.12.2.2–5 (filtering out an inapplicable candidate leaves certainty determined by the remaining set).
- **Impact:** Unlike `dropped_bare` (lines `1008` / `2095`), removing an unsure candidate at `963` / `1026` (or `2050` / `2112`) leaves `maybe = true`. If only one sure candidate remains, `1032` runs `java_only_left` and can downgrade `PICK_SURE` to `PICK_GUESS`; if multiple sure candidates remain, `1050` skips the static-import check and `1071` sets `can_ambig = false`, downgrading `PICK_AMBIG` to `PICK_GUESS`.
- **Minimal fix:** Recompute `maybe` from `is_unsure[i]` over the remaining `fit` entries after the filtering block (before line `1030` / `2115`).

### 12. Instance-qualified method references accept `static` methods

- **Where:** `engine/sem/java_over.blood:2565` (`java_mref_fits`), `engine/sem/java_over.blood:2664` (`java_mref`).
- **JLS rule:** §15.13.1 (a method reference of the form `ExpressionName :: [TypeArguments] Identifier` or `Primary :: [TypeArguments] Identifier` matches only instance methods, never `static` methods).
- **Minimal Java repro:**
  ```java
  import java.util.function.IntConsumer;
  class C {
      static void m() {}
      void m(int x) {}
      static int call(Runnable r) { return 1; }
      static int call(IntConsumer c) { return 2; }
      void test(C obj) { call(obj::m); } // expected: call(IntConsumer)
  }
  ```
- **Expected vs actual:** `java_mref_fits` skips `S_STATIC` for `TY_TYPE` (`2571`), but does not skip `S_STATIC` for `TY_INST` (`2565`), so `call(Runnable)` stays applicable via the static method `C.m()`.
- **Minimal fix:** Add `if q.w.x.sym(mc.r).flags & S_STATIC != 0 { continue }` at `2565` and remove `S_STATIC` entries when `t.k == TY_INST` at `2664`.

### 13. Minor edge cases affecting functional-interface applicability

- **`java_over.blood:1185` (`java_takes`):** For `ARG_METHOD` / `ARG_LAMBDA` targeting a `TY_VAR` parameter, `java_takes` unconditionally returns `UNSURE` without checking whether the type variable's bounds contain any interface. Combined with line `983` (which treats any interface bound as `tv_if = true` without checking `java_sam`), a `<T extends NonFunctionalInterface> void f(T)` overload remains in `fit` alongside `void f(Runnable)`.
- **`engine/sem/java.blood:3070` (`java_typed_lambda`, called from `java_over.blood:242`):** `(var x) -> ...` (Java 11 local-variable syntax for lambda parameters) satisfies `toks[a + 1].kind == T_IDENT && !is_punct(toks[a + 2], COMMA) && !is_punct(toks[a + 2], RP)`, so it is marked `explicit = true` even though §15.27.1 / §15.12.2.2 treats `var`-parameter lambdas as implicitly typed (not pertinent to applicability).

### Related (outside `engine/sem/java_over.blood`): `java_goes_in` on non-enclosing bounded type variables

- **Where:** `engine/sem/java_ex.blood:501-512` (`java_goes_in`).
- **JLS rule:** §15.12.2.5 (`<T extends Number> void f(T)` and `void f(Number)` are mutually at least as specific: `T <: Number` via upper bound and `Number <: T[T:=Number]`).
- **Minimal Java repro:**
  ```java
  class C {
      static <T extends Number> int f(T x) { return 1; }
      static int f(Number x) { return 2; }
      static void test(Integer i) { f(i); } // expected: ambiguous
  }
  ```
- **Expected vs actual:** `java_nearer(f(T), f(Number))` calls `java_goes(Number, T)`. Because `!java_inside(T)`, line `512` returns `UNSURE` instead of `FITS` even when `T`'s bound (`Number`) is a subtype of `to` (`Number`), so `java_nearer(f(T), f(Number))` is `false` while `java_nearer(f(Number), f(T))` is `true`, picking `f(Number)` with `PICK_SURE` instead of `PICK_AMBIG`.
- **Minimal fix:** Inside the loop at `java_ex.blood:507-511`, if `q.java_goes(to, b) == FITS`, return `FITS` (when `b` is a guaranteed upper bound of `from`).

---

## False Alarms Checked

1. **Varargs methods considered in Phase 0 (strict) and Phase 1 (loose) when `pl == n` (`java_choose_in:913-916`, `java_choose_j_in:1999-2002`):** Correct per JLS §15.12.2 / §15.12.2.2–3. A variable-arity method `m(T...)` is treated as fixed-arity `m(T[])` in Phases 1 and 2 (e.g., `m(null)` and `m(new String[0])` match `m(String...)` ahead of `m(Object)`).
2. **Unchecked conversion permitted in strict/loose/varargs applicability phases (`java_ex.blood:591-592,611-612`):** Not a phase-drop bug. Per JLS §5.3 and §15.12.2.2–4, both strict and loose invocation contexts permit unchecked conversion (§5.1.9); raw `List` does match `List<String>` in Phase 1. *(The real bug is allowing unchecked conversion during §15.12.2.5 specificity — see Bug #1. Return/throws erasure per §15.12.2.6 is also not tracked by `java_choose`.)*
3. **Zero-parameter lambdas marked `explicit = true` (`java_over.blood:242`):** Correct per JLS §15.27.1 and §15.12.2.2; a zero-parameter lambda is explicitly typed and pertinent to applicability.
4. **Primitive vs boxed specificity (`java_takes:1228,1240`, `java_nearer:1383`):** Correct. `java_nearer` passes `strict = true`, so `int` and `Integer` are incomparable in §15.12.2.5 while `int <: long` and `Integer <: Number`.
5. **Varargs `f(int...)` vs `f(Integer...)` specificity (`java_nearer:1383`):** Correct. `strict = true` in Phase 2 (`spread = true`) forbids boxing/unboxing during varargs-to-varargs specificity, yielding `PICK_AMBIG` for `f(1, 2)`.
6. **Non-null argument rejected for `W_EXTENDS` parameter (`java_takes:1246`, `java_takes_j:1827`):** Correct. Upper-bounded wildcard formal parameters reject non-null standalone arguments due to capture conversion.
7. **`a.any` (e.g., `none()` / `same(null)`) rejected for primitives in strict phase (`java_takes:1222`, `java_takes_j:1801`):** Correct. Returning `MISFIT` when `strict && rank(p) < 99` ensures reference overloads beat primitive overloads in Phase 0.
8. **Static vs instance applicability in `java_choose`:** Correct per JLS §15.12.2 vs §15.12.3 (call-site appropriateness is Step 3, not overload resolution).
9. **`java_only_left` short-circuit for unknown non-poly value args targeting `Object` (`java_over.blood:857-869`):** Correct. Any non-`void` non-poly value expression is loose-compatible with `java.lang.Object`, so Phase 3 (varargs) cannot be entered.
10. **Prior fix `fix/3e3-ls-scaling2-chain-check`:** Checked read-only; its `java_over.blood` change (`pair(y.pmax.to_u32(), meta)` -> `pair(0u32, meta)` in `can_ambig_cross_parent` / `can_ambig_cross_parent_j`) is not in base `6bcdb06d` and is not duplicated here.
