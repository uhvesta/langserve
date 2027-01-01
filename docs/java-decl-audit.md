# Java Declaration Audit (`engine/sem/java_decl.blood`)

- **Base commit:** `6bcdb06d`
- **Primary file:** `engine/sem/java_decl.blood` (4,897 lines)
- **Supporting files cross-checked:** `engine/sem/java_check.blood`, `engine/sem/java.blood`, `engine/sem/java_over.blood`, `engine/sem/java_ex.blood`, `engine/sem/java_cover.blood`, `engine/sem/java_ty.blood`, `engine/sem/java_throw.blood`, `engine/sem/java_flow.blood`, `engine/syn/java.blood`, `engine/syn/java_tree.blood`
- **Scope:** JLS §8.1–§8.10 (Classes, Fields, Methods, Constructors, Enums, Records) and §9.1–§9.8 (Interfaces, Annotation Interfaces, Functional Interfaces), plus interacting access/type-parameter rules from §4.4, §4.5, §4.8, §6.6, §7.6, §14.3, and §15.9.5.
- **Method:** Pure static specification and codebase audit against JLS rules. No compiler or runtime commands were executed.

## Already Fixed on Sibling Branches (Excluded Below)

These defects exist in base `6bcdb06d` but are already fixed on sibling branches and are therefore not re-listed as open bugs:

- **`df68b1c2`** — `jd_concrete_arg_clash` unwrapping matching array layers (`engine/sem/java_decl.blood:353`); inherited-vs-inherited erasure clashes for inherited type parameters and parameterized arrays (`engine/sem/java_decl.blood:1989`, `2004-2011`).
- **`d4b89a4c`** — `protected-access` check on superclass/superinterface clauses (`engine/sem/java_decl.blood:474+`); removing the `sup_kind != K_INTERFACE` exemption for `m_static && !s_static` (`override-static`, `engine/sem/java_decl.blood:994`); `jd_same_pkg_chain` package-private inheritance chain check in `jc_access` (`engine/sem/java_decl.blood:2601+`); `jd_ty_is_sub` handling `TY_VAR` and intersection receivers in `jc_access` (`engine/sem/java_decl.blood:2659`); `protected-access` check on nested member types in `jc_type_access` (`engine/sem/java_decl.blood:2808+`).
- **`6eda3319`** (parser-side, affects `java_throws` / `java_params_of`) — removing the 4,000-byte `sym.params` truncation cap at `engine/syn/java.blood:598`.

---

## Summary of Open Findings

| ID | Severity | Area | Location (`engine/sem/java_decl.blood`) | JLS |
|---|---|---|---|---|
| DECL-01 | High | Duplicate fields / enum constants | absent in `jc_decl` | §8.3, §8.9.1, §8.10.1, §9.3 |
| DECL-02 | High | Duplicate member types, enclosing-name shadowing, local classes, cross-file top-level types | `396-410` | §7.6, §8.1, §9.1, §14.3 |
| DECL-03 | High | Invalid `extends` / `implements` / `permits` clauses & type-var supertypes & `java.lang.Record` | `413`, `428-430`, `466-495`, `571` | §8.1.4, §8.1.5, §8.9, §8.10, §9.1.3, §9.6 |
| DECL-04 | High | Pre-Java 16 `static` member restrictions in inner classes (and feature version gating) | `3365`, `3412`, `3493` | §8.1.3, §8.10, §14.3 |
| DECL-05 | High | Enum & record constructor rules (`super(...)`, recursive/late `this(...)`/`super(...)`, compact ctor) | `1375-1391`, `1423`, `2046` | §8.8.7, §8.9.2, §8.10.4.1, §8.10.4.2 |
| DECL-06 | High | Enum user-declared `values()` / `valueOf(String)` not rejected | absent in `jc_decl` | §8.9.3 |
| DECL-07 | High | `jc_check_anon` skips override compatibility, duplicates, and `abstract` method checks | `4675-4810` | §8.4.8, §8.9.1, §15.9.5 |
| DECL-08 | High | Override return-type checks skip generic methods, `TY_VAR` supertypes, arrays, and raw supertypes | `1012-1044`, `1174-1192` | §8.4.5, §8.4.8.3 |
| DECL-09 | High | Checked `throws` checks skip `TY_VAR` exceptions and `static`-hiding-`static` | `1010`, `1046-1062`, `1193-1211` | §8.4.6, §8.4.8.2, §8.4.8.3 |
| DECL-10 | High | Default method conflicts & unrelated interface return types skip `K_ENUM` and trust inaccessible superclass methods | `1526`, `1578-1582`, `1609-1610`, `1639` | §8.4.8.4, §8.9, §9.4.1, §9.4.1.3 |
| DECL-11 | High | Record header, canonical constructor, explicit/implicit accessor, and compact body gaps | `1286-1351`, `1394-1409`, `1458-1471`, `1507`, `2220-2230` | §8.10.1, §8.10.3, §8.10.4 |
| DECL-12 | High | Sealed hierarchy & `permits` gaps (same-file, same-package, unresolved, duplicates, local/anon) | `105-106`, `430`, `559-568`, `576-601` | §8.1.6, §9.1.4, §15.9.5 |
| DECL-13 | Medium | `jd_has_kw` / `jd_has_non_sealed` scan inside `@Ann(...)` arguments | `74-83`, `278-281`, `505-508` | §3.9, §8.1.1.2 |
| DECL-14 | Medium | `jc_type_access` not called on `extends`/`implements` or type-parameter bounds | `443-460`, `3920-3921`, `3979` | §4.4, §6.6, §8.1.3 |
| DECL-15 | Medium | Implicit `super()` private-constructor check relies on stale `q.at_sym` | `2077` (`java_over.blood:548-556`) | §6.6.1, §8.8.7 |
| DECL-16 | Medium | Missing `jd_same_pkg_chain` check in `jc_decl` override and erasure-clash loops | `895`, `924`, `1125`, `1867`, `1917`, `1956` | §8.2, §8.4.8.1 |
| DECL-17 | Medium | `duplicate-interface-args` & `jc_sam_exact` miss raw+parameterized, wildcards, and raw supertype erasure | `522-534`, `4025-4037`, `4592`, `4609` | §4.4, §4.8, §8.1.5, §9.1.3 |
| DECL-18 | Medium | Residual erasure-clash gaps (single-supertype iface/enum/abs-vs-conc, chained TV bounds, generic-vs-nongeneric, `TY_VAR`-vs-`TY_INST`/array) | `1700`, `1735`, `1815-1821`, `1882`, `1929-1930` | §8.4.2, §8.4.8.3, §8.4.8.4, §9.4.1 |
| DECL-19 | Medium | `jd_implements` does not unwrap array layers; `conc` includes `me`'s `private` methods | `326-330`, `663` | §8.1.1.1, §8.4.8.1 |
| DECL-20 | Medium | `jc_type_check` skips arrays of parameterized types and `? super` wildcard bounds | `2416`, `2489` | §4.5, §4.5.1 |
| DECL-21 | Medium | `@FunctionalInterface` accepted on `@interface` | `1219` | §9.6, §9.8 |
| DECL-22 | Medium | Annotation decl gaps (`Object`/`Annotation` clashes, `jd_ann_has_cycle` visited set, raw-byte header scans) | `2834-2852`, `2864-2899`, `2964-2965`, `3089-3113`, `3191-3226` | §9.6.1, §9.6.3, §9.6.4 |
| DECL-23 | Low | Missing `sealed`/`permits` restricted type names; un-gated `yield`/`record`/`@SafeVarargs` `private` | `368`, `862`, `3947` | §3.9, §8.1, §9.6.4.7 |
| DECL-24 | Low | `private` subclass method hiding/clashing emits `weaker-access` instead of `override-static` / `override-final` | `898-900` | §8.4.8.2, §8.4.8.3 |
| DECL-25 | Low | Minor sealed wording/early-break & record accessor visibility gated on known types | `557`, `584-585`, `1460-1470` | §8.1.6, §8.10.3 |

---

## High-Severity Findings

### DECL-01 — No duplicate field or enum constant declaration check
- **Location:** Absent in `jc_decl` (`engine/sem/java_decl.blood`); verified across `engine/sem/` and `engine/syn/` that `already-defined` only fires for local variables, parameters, and pattern bindings (`java_check.blood:2361`, `java_flow.blood:282, 441, 599`).
- **JLS rule:** §8.3 (class fields), §9.3 (interface fields), §8.9.1 (enum constants share the field namespace), §8.10.1 (record components and `static` fields).
- **Minimal Java repro:**
  ```java
  class C { int x; static String x; }
  interface I { int X = 1; int X = 2; }
  enum E { A, A; int B; static int B; }
  record R(int x) { static int x = 1; }
  ```
- **Expected:** Error on every duplicate field or enum constant name within the same type declaration.
- **Actual:** Silently accepted.
- **Minimal fix proposal:** In `jc_decl`, collect a `Set<u32>` of declared `K_FIELD` and `K_VARIANT` symbol hashes whose `parent == me` (including synthesized record component fields) and report `duplicate-field` on any repeat (using the declaration token for the second occurrence).

### DECL-02 — No duplicate member type, enclosing-name shadowing, or local class check
- **Location:** `engine/sem/java_decl.blood:396-410`.
- **JLS rule:** §7.6 (top-level type uniqueness across a package), §8.1 / §9.1 (member type uniqueness and prohibition against sharing the simple name of any enclosing class or interface), §14.3 (local class uniqueness in the same scope).
- **Minimal Java repro:**
  ```java
  class Outer {
      class Inner {}
      class Inner {}
      class Outer {}
      void m() { class L {} class L {} }
  }
  ```
- **Expected:** Errors for duplicate `Inner`, nested `Outer` shadowing enclosing `Outer`, and duplicate local `L`.
- **Actual:** Line 396 guards the duplicate-type loop with `if y.parent == NONE && y.flags & S_LOCAL == 0`, and only scans `0..me` within `cx.file`. All three cases above (and cross-file duplicate top-level types in the same package) are silently accepted.
- **Minimal fix proposal:**
  - For member types (`y.parent != NONE && y.flags & S_LOCAL == 0`), scan sibling symbols with `s.parent == y.parent && is_type_kind(s.kind) && s.h == y.h` for duplicates, and walk enclosing type symbols checking `ey.h == y.h` to reject enclosing-name shadowing.
  - For local classes, track local type names in `JCheck` / enclosing block scope in `java_decl.blood` (or `jc_members` / `jc_s`).
  - For cross-file top-level duplicates, check `q.w.x.java_tops(my_pkg, y.h)` when `java_tops` contains another non-external file with the same top-level name.

### DECL-03 — Invalid `extends` / `implements` / `permits` clauses, type-variable supertypes, and `java.lang.Record`
- **Location:** `engine/sem/java_decl.blood:413`, `428-430`, `466-495`, `571`.
- **JLS rule:** §8.1.4 (at most one superclass; no type variables), §8.1.5 (no type variables in `implements`), §8.9 (enums may not have `extends` or `permits`), §8.10 (records may not have `extends` or `permits`; ordinary classes may not directly extend `java.lang.Record`), §9.1.3 (interfaces may not have `implements`), §9.6 (`@interface` may not have `extends` or `implements`).
- **Minimal Java repro:**
  ```java
  class A {} class B {}
  class C extends A, B {}
  class D extends Record {}
  class E<T> extends T {}
  class F<T> implements T {}
  enum G extends Runnable { X }
  enum H permits I { X }
  record R(int x) extends A {}
  interface I implements Runnable {}
  @interface Ann extends Runnable {}
  @interface Ann2 implements Runnable {}
  ```
- **Expected:** Compile error on every declaration above.
- **Actual:**
  - Line 413 includes `K_CLASS` (which includes records via `S_RECORD`), `K_INTERFACE` (which includes `@interface`), and `K_ENUM`, with no rejection of `extends` on records, `extends` on enums, `implements` on interfaces, or `extends`/`implements` on `@interface`.
  - Lines 428–429 loop across commas with `mode = 1`, accepting multiple superclasses (`extends A, B`) and resetting `mode` on repeated `extends`/`implements` keywords without error.
  - Line 478 checks `y.kind == K_CLASS && mode == 1`, so `enum G extends Runnable` falls into the `else` branch (line 486) and passes silently because `Runnable` is `K_INTERFACE` (and `enum G extends A` emits misleading `"interface expected here"`).
  - Line 466 handles only `bt.k == TY_INST`, silently ignoring `bt.k == TY_VAR`.
  - Line 483 checks `java.lang.Enum` but not `java.lang.Record` (which is `abstract`, not `final`, so line 481 misses it).
  - Line 571 skips `can_seal` for enums/records without rejecting a written `permits` clause (`enum H permits I {}`, `record R() permits I {}`).
- **Minimal fix proposal:** Track `ext_count` and clause keywords seen in lines 425–498: reject `mode == 1` on `S_RECORD`, `K_ENUM`, and `is_ann_type`; reject `mode == 2` on `K_INTERFACE`; reject `ext_count > 1` on `K_CLASS`; reject repeated `extends`/`implements` clauses; reject `bt.k == TY_VAR` in `extends`/`implements`; check `java.lang.Record` alongside `java.lang.Enum` at line 483; and reject `y.params.len > 0` (`permits`) when `y.kind == K_ENUM || y.flags & S_RECORD != 0 || is_ann_type`.

### DECL-04 — Missing pre-Java 16 `static` declaration restrictions inside inner classes
- **Location:** `engine/sem/java_decl.blood:3365` (`jc_type_mods`), `3412` (`jc_field_mods`), `3493` (`jc_method_mods`); `engine/sem/java_check.blood:2909` (`J_INIT`).
- **JLS rule:** §8.1.3 (Java 8–15 forbid `static` methods, `static` initializers, non-constant `static` fields, and `static` nested classes / member interfaces / `@interface`s / enums inside non-static inner, local, or anonymous classes; Java 16+ allows them). Also §8.10 / §14.3 for Java 16+ `record` and local interfaces/enums.
- **Minimal Java repro (with `java_ver = 11`):**
  ```java
  class Outer {
      class Inner {
          static int x = 1;
          static void f() {}
          static {}
          interface I {}
          enum E { A }
          static class S {}
      }
  }
  ```
- **Expected:** Error on each `static` member / implicitly static member type (and non-constant `static` field) when targeting Java < 16.
- **Actual:** No `java_ver` check for 16 exists anywhere in `java_decl.blood` or `java_check.blood`; all are accepted unconditionally.
- **Minimal fix proposal:** Add a helper `Q.jd_in_inner_class(me)` returning true when `me` is a non-static member class (`parent` is a class/enum and `S_STATIC | S_RECORD` not set), a local class, or an anonymous class. When `q.w.proj.java_ver > 0 && q.w.proj.java_ver < 16` and `jd_in_inner_class` holds, reject `static` methods, `static {}` initializers, `static`/interface/enum/record member types, and `static` fields that are not `final` primitive/`String` initialized with a constant expression.

### DECL-05 — Missing enum and record constructor rules (`super(...)`, recursive/late `this(...)`/`super(...)`, compact ctor invocations)
- **Location:** `engine/sem/java_decl.blood:1375-1391`, `1423`, `2046`.
- **JLS rule:** §8.8.7 (explicit constructor invocation must be first statement pre-Java 25; no recursive `this(...)` cycles), §8.9.2 (enum constructors may not contain `super(...)`), §8.10.4.1 / §8.10.4.2 (compact constructors may not contain `this(...)` or `super(...)`).
- **Minimal Java repro:**
  ```java
  enum E {
      A;
      E() { super("A", 0); }
      E(int x) { this(0L); }
      E(long l) { this(0); }
  }
  record R(int x) {
      R { super(); }
      R(String s) { this(0L); }
      R(long l) { this(""); }
  }
  ```
- **Expected:** Errors for `super(...)` in enum constructor, recursive `this(...)` in both `E` and `R`, and `super()` in compact constructor `R { ... }`.
- **Actual:**
  - Line 2046 gates late-invocation and `recursive-ctor` checks on `y.kind == K_CLASS && y.flags & S_RECORD == 0`, completely skipping both enums and records.
  - Nothing checks for forbidden `super(...)` inside enum constructors.
  - Lines 1375–1391 (compact constructor) omit the `c.first_call(cx, m, KW_THIS) || c.first_call(cx, m, KW_SUPER)` check performed for normal canonical constructors at line 1423.
- **Minimal fix proposal:** Run the late-invocation and `recursive-ctor` blocks (lines 2155–2207) for `K_CLASS` (including `S_RECORD`) and `K_ENUM`; only gate the implicit `super()` and enclosing-instance blocks (lines 2058–2154) on `y.kind == K_CLASS && y.flags & S_RECORD == 0`. For `K_ENUM`, reject any explicit `super(...)` call (`jd_is_ctor_call` returning `KW_SUPER`). For compact constructors (line 1375), also reject `this(...)` / `super(...)` via `jd_has_ctor_call` (inside `jd_compact_body` or alongside `c.first_call`).

### DECL-06 — Enum does not reject user-declared `values()` or `valueOf(String)`
- **Location:** Absent in `jc_decl` (`engine/sem/java_decl.blood`).
- **JLS rule:** §8.9.3 (every enum implicitly declares `public static E[] values()` and `public static E valueOf(String)`; declaring a method with either signature is a compile-time error).
- **Minimal Java repro:**
  ```java
  enum E {
      A;
      public static E[] values() { return null; }
      public static E valueOf(String s) { return null; }
  }
  ```
- **Expected:** Duplicate-method error on both `values()` and `valueOf(String)`. (Overloads like `valueOf(int)` remain valid.)
- **Actual:** Silently accepted because the synthesized methods are not in `own_ms` (line 1770) and no special check exists.
- **Minimal fix proposal:** In `jc_decl` when `y.kind == K_ENUM`, for each own `K_METHOD` check if `(my.h == hash(b"values") && my.pmax == 0)` or `(my.h == hash(b"valueOf") && my.pmin == 1 && my.pmax == 1 && q.is_java(q.java_params_of(m_ref)[0], JV_STRING))` and emit a duplicate-method error.

### DECL-07 — `jc_check_anon` skips override compatibility, duplicate methods, and `abstract` method declarations
- **Location:** `engine/sem/java_decl.blood:4675-4810` (called from `java_check.blood:2199, 2926`; `jc_body` at `java_check.blood:2847` does not invoke `jc_decl`).
- **JLS rule:** §15.9.5 (anonymous class bodies), §8.9.1 (enum constant bodies), §8.4.8 (override requirements), §8.4.2 (duplicate signatures).
- **Minimal Java repro:**
  ```java
  class Base { final void fin() {} static void st() {} }
  enum E {
      A {
          public String name() { return ""; }
          abstract void nope();
      }
  }
  class Test {
      void m() {
          new Runnable() { void run() {} };
          new Runnable() { public int run() { return 0; } };
          new Runnable() { public void run() throws java.io.IOException {} };
          new Base() { void fin() {} void st() {} };
          new Object() { abstract void abs(); };
      }
  }
  ```
- **Expected:** Errors for `override-final` (`name`, `fin`), `override-static` (`st`), `weaker-access` (`void run()`), `incompatible-return` (`int run()`), `override-throws` (`throws IOException`), and `not-abstract` (directly declared `abstract` methods `nope`, `abs`).
- **Actual:** `jc_check_anon` checks only inherited `not-abstract`, `@Override` (and diamond non-private override), and swapped-type-variable `erasure-clash`. All other checks are skipped.
- **Minimal fix proposal:** Reuse the override-check helper from `jc_decl` (lines 978–1063) against `sup_list` for each non-private method in `bn`, flag any `my.flags & S_ABSTRACT != 0` directly declared inside `bn`, and run the same-body duplicate signature check across `bn`'s methods.

### DECL-08 — Override return-type compatibility gaps: generic methods, `TY_VAR` supertypes, arrays, and raw supertypes
- **Location:** `engine/sem/java_decl.blood:1012-1044` and `1174-1192`.
- **JLS rule:** §8.4.5 (return-type-substitutability), §8.4.8.3.
- **Minimal Java repro:**
  ```java
  interface I<T> { T get(); }
  class C<T> implements I<T> { public String get() { return ""; } }

  class Base {
      <T> void f(T x) {}
      String[] arr() { return null; }
  }
  class Sub<U extends Number> extends Base {
      <T> int f(T x) { return 0; }
      U arr() { return null; }
  }

  class GenBase<T extends Number> { T num() { return null; } }
  class RawSub extends GenBase { String num() { return ""; } }
  ```
- **Expected:** `incompatible-return` on `C.get`, `Sub.f`, `Sub.arr`, and `RawSub.num`.
- **Actual:**
  - Lines 1012 and 1174 skip all return-type checks when `my.tparams.len != 0 || sy.tparams.len != 0`.
  - Lines 1021 and 1033 both skip when `st.k == TY_VAR` (covers `C.get` and `RawSub.num` where `s_args` is empty so `java_subst` leaves `st` as `TY_VAR`).
  - Line 1021 requires `st.k == TY_INST`, skipping `st.is_b("array")` (`Sub.arr`).
  - Line 1028 treats any upper bound `b.k == TY_VAR` as `any_ok = true`, missing mismatches against type-variable bounds.
  - Line 1183 (inherited superclass vs interface) omits the `rt.k == TY_VAR && st.k == TY_INST` branch entirely.
- **Minimal fix proposal:**
  - Extract a shared `jd_check_override_ret(rt, st)` helper used by both lines 1012 and 1174.
  - When `s_args` is empty and `sup_r` is generic (raw supertype), erase `st` via `q.java_erased(st)` instead of leaving `sup_r`'s `TY_VAR` uninstantiated.
  - Allow `st.is_b("array")` in the `rt.k == TY_VAR` branch (checking `b.k == TY_VAR` against `st` recursively instead of returning `any_ok = true`).
  - When `st.k == TY_VAR`, reject unless `rt` is the same `TY_VAR` (or, for generic methods with equal type-parameter arity, alpha-equivalent after renaming `sref`'s type parameters to `m_ref`'s).
  - For generic methods with equal `tparams` arity, perform the return check after substituting `sref`'s type parameters to `m_ref`'s.

### DECL-09 — Checked `throws` checks skip `TY_VAR` exceptions and `static`-hiding-`static`
- **Location:** `engine/sem/java_decl.blood:1010`, `1046-1062`, `1193-1211`.
- **JLS rule:** §8.4.6 (throws clause compatibility), §8.4.8.2 (hiding), §8.4.8.3 (requirements apply to both overriding and hiding).
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  import java.sql.SQLException;

  class Base {
      void a() {}
      static int b() { return 0; }
      static void c() {}
  }
  class Sub<E extends IOException> extends Base {
      void a() throws E {}
      static String b() { return ""; }
      static void c() throws IOException {}
  }

  interface I<E extends IOException> { void f() throws E; }
  class Impl<E extends IOException> implements I<E> {
      public void f() throws SQLException {}
  }
  ```
- **Expected:** `override-throws` on `Sub.a`, `Sub.c`, and `Impl.f`; `incompatible-return` on `Sub.b`.
- **Actual:**
  - Lines 1050 and 1198 execute `if e.k == TY_VAR || q.ex_checked(e) != FITS { continue }`, ignoring thrown type variables even when their upper bound is checked.
  - Lines 1054 and 1202 execute `if se.k == TY_VAR || q.ex_under(e, se) != MISFIT { allowed = true; break }`, letting any exception match any supertype `TY_VAR`.
  - Line 1010 wraps both return-type and `throws` checks inside `if !m_static && !s_static`, skipping both for `static`-hiding-`static` (and when `m_static && s_static`, line 1010 skips them even though JLS §8.4.8.3 requires return-type substitutability and `throws` compatibility for hiding as well).
- **Minimal fix proposal:**
  - Remove the `!m_static && !s_static` guard (or run the same return and `throws` checks when `m_static && s_static` for `sup_kind != K_INTERFACE`).
  - For `e.k == TY_VAR`, inspect `q.java_bounds(e)` to determine whether it is checked, and require some `se` where `e` matches `se` (or `e`'s bound is a subtype of `se`).
  - For `se.k == TY_VAR`, do not unconditionally set `allowed = true`; only allow when `e` is the same `TY_VAR` (or, for a raw supertype, erase `se` to its bound before calling `ex_under`).

### DECL-10 — Default method conflicts and unrelated interface return types skip `K_ENUM` and trust inaccessible superclass methods
- **Location:** `engine/sem/java_decl.blood:1526`, `1578-1582`, `1609-1610`, `1639`.
- **JLS rule:** §8.4.8.4 (inheriting unrelated defaults / abstract+default), §8.9 (enums may implement interfaces), §9.4.1, §9.4.1.3 (unrelated return types across superinterfaces).
- **Minimal Java repro:**
  ```java
  interface I1 { default void f() {} }
  interface I2 { default void f() {} }
  enum E implements I1, I2 { A }

  // package p1:
  public class Base { void f() {} }
  // package p2:
  public class Sub extends p1.Base implements I1, I2 {}
  ```
- **Expected:** `default-conflict` on both `E` and `Sub`.
- **Actual:**
  - Line 1526 checks `y.kind == K_CLASS || y.kind == K_INTERFACE`, skipping `K_ENUM` completely (so neither `default-conflict` nor unrelated-return-type checks run on enums).
  - Line 1581 pushes superclass methods into `cls_ms` without checking `S_PUBLIC | S_PROTECTED` or same-package inheritance chain, so `p1.Base`'s uninherited package-private `f()` sets `handled = true` at lines 1610 and 1639, suppressing both `default-conflict` and `incompatible-return` in `p2.Sub`.
- **Minimal fix proposal:** Include `y.kind == K_ENUM` at line 1526. At line 1578–1582, filter superclass methods using `sy.flags & (S_PUBLIC | S_PROTECTED) != 0 || q.jd_same_pkg_chain(me_ref, sup_r, spkg, 0)` (see also DECL-16).

### DECL-11 — Record header, canonical constructor, explicit/implicit accessor, and compact body gaps
- **Location:** `engine/sem/java_decl.blood:1286-1351`, `1394-1409`, `1458-1471`, `1507`, `2220-2230`.
- **JLS rule:** §8.10.1 (record components), §8.10.3 (record accessors), §8.10.4.1 (canonical constructors), §8.10.4.2 (compact constructors).
- **Minimal Java repro:**
  ```java
  import java.util.List;

  class Outer<T> {
      record Inner(T x) {} // T is non-static outer type param; record is implicitly static
  }
  record R1(final int x, var y, List<int> z) {}
  record R2(int a[]) {}
  record R3(List<String> xs) {
      public R3(List<Integer> xs) {}        // wrong type arg in canonical ctor
      public List<Integer> xs() { return null; } // wrong type arg in accessor
  }
  record R4(String[] xs) {
      public int[] xs() { return null; }    // wrong array elem type
      public String xs() { return ""; }     // array vs non-array
  }
  record R5<T, U>(T x) {
      public U x() { return null; }         // wrong type variable
  }
  record R6(int x) {
      public R6 { (this.x) = 1; }           // parenthesized assignment to final component
  }
  interface I { default String x() { return ""; } }
  record R7(int x) implements I {}          // implicit accessor clashes with default method
  ```
- **Expected:** Errors on every record above.
- **Actual:**
  - Record header scan (lines 1286–1351) never calls `jc_type_check` / `jc_type_access` on component types, never rejects component modifiers (`final`, `public`, etc.), never rejects `var` or `void`, and skips forbidden-name / duplicate-component checks for C-style array brackets (`int a[]`) because line 1316 takes `ce - 1` (`]`) as the name token.
  - Canonical constructor matching (line 1404) checks only `java_same_erased`, not exact type equality (`List<Integer>` and raw `List` are silently accepted for `List<String>`).
  - Explicit accessor return-type check (line 1463) compares only primitive names and `rt.r != ct.r` when both are `TY_INST`, silently ignoring type arguments (`List<Integer>` vs `List<String>`), arrays (`String` vs `String[]`, `int[]` vs `String[]`), and `TY_VAR` (`U` vs `T`, `String` vs `T`). Lines 1466–1470 also nest `public` and non-`static` checks inside `if rt.known() && ct.known() && !q.doubt`.
  - Implicit accessor vs interface check (line 1507) skips non-abstract (`default`) interface methods.
  - `jd_compact_body` (lines 2220–2230) does not unwrap parentheses around `(this.x) = 1`.
- **Minimal fix proposal:**
  - For each record component `[st, ce)`, reject modifiers before the type, reject `var`/`void`, reject trailing `[]` after the component name, and invoke `jc_type_check` + `jc_type_access` on the component type tokens (with `c.static_ = true` or `me_ref` since records are implicitly static).
  - In canonical constructors (line 1404) and explicit accessors (line 1463), compare exact types (`q.java_same(rt, ct) == MISFIT` — rejecting raw-vs-parameterized mismatches and array/`TY_VAR` mismatches), and move the `S_PUBLIC` / `S_STATIC` checks outside `if rt.known() && ct.known() && !q.doubt`.
  - Remove `if !q.java_abstract(sref) { continue }` at line 1507 so `default` interface methods are also checked for return-type compatibility against implicit record accessors.
  - Unwrap `c.bare(...)` on `lhs` and `recv` in `jd_compact_body` (line 2222–2224).

### DECL-12 — Sealed hierarchy and `permits` gaps
- **Location:** `engine/sem/java_decl.blood:105-106`, `430`, `559-568`, `576-601`, and `jc_check_anon:4642`.
- **JLS rule:** §8.1.6, §9.1.4, §15.9.5.
- **Minimal Java repro:**
  ```java
  // File S.java
  public sealed class S {}

  // File Sub.java (different compilation unit!)
  public final class Sub extends S {}

  // Same file:
  sealed class S2 permits A, A {}
  final class A extends S2 {}
  sealed class S3 permits DoesNotExist {}
  sealed class S4 {
      void m() { class Local extends S4 {} } // illegal local subclass suppresses sealed-no-subclasses
  }
  // Also: new S() {} (anonymous subclass of sealed type)
  ```
- **Expected:** Errors on `Sub` (not in same compilation unit as `S`), duplicate `A` in `S2`'s `permits`, unresolved `DoesNotExist` in `S3`'s `permits`, `S4` having no valid subclasses (plus `sealed-local`), and anonymous subclasses of sealed types.
- **Actual:**
  - When `by.params.len == 0` (omitted `permits`), lines 559–568 do not verify `b.r.file == cx.file`.
  - Neither lines 559–568 nor 576–587 verify same-package placement in unnamed modules (`bpkg == my_pkg`).
  - Line 430 sets `mode = 0` when seeing `permits`, skipping `jc_type_check` on `permits` entries; line 577 discards `_all_ok`, silently accepting unresolved or primitive names.
  - Lines 577–587 do not detect duplicate entries in `permits`.
  - Line 592 (`sealed-no-subclasses`) checks only `is_type_kind(os.kind)`, counting illegal `S_LOCAL` and anonymous (`os.name.len == 0`) classes as subclasses.
  - `jc_check_anon` does not reject extending/implementing a `S_SEALED` type.
- **Minimal fix proposal:**
  - In the `else` branch of `if by.params.len > 0` (line 559), report `not-permitted` if `b.r.file != cx.file`.
  - Check `bpkg == my_pkg` when `q.java_file_mod(b.r.file) == NONE` for both `by.params.len > 0` and `permits` entries.
  - Track a `seen_perm: Set<Ref>` in lines 577–587 to reject duplicates, and validate `permits` entries with `jc_type_check` (reporting `undefined` if unresolved).
  - Skip `os.flags & S_LOCAL != 0 || os.name.len == 0` at line 592.
  - Reject `sy_sup.flags & S_SEALED != 0` in `jc_check_anon` (except when `is_econst`).

---

## Medium-Severity Findings

### DECL-13 — `jd_has_kw` and `jd_has_non_sealed` do not skip `@Ann(...)` arguments
- **Location:** `engine/sem/java_decl.blood:74-83`, `278-281`, `505-508`.
- **JLS rule:** §3.9 (contextual keywords are valid identifiers in annotations), §8.1.1.2.
- **Minimal Java repro:**
  ```java
  @interface Tag { boolean sealed() default false; }
  @Tag(sealed = true)
  class Plain {}

  sealed class Base permits Sub {}
  @Tag(sealed = true)
  class Sub extends Base {} // missing final / sealed / non-sealed
  ```
- **Expected:** `Plain` has no error; `Sub` reports `sealed-modifier`.
- **Actual:** `jd_has_kw` scans all tokens in `[n.a, n.t)` without skipping annotation groups `(...)`. `sealed` inside `@Tag(sealed = true)` sets `is_sealed = true`, causing a spurious `sealed-no-subclasses` on `Plain` and suppressing `sealed-modifier` on `Sub`. The same issue affects `jd_has_non_sealed` (e.g. `@Tag(value = non - sealed)`).
- **Minimal fix proposal:** Reuse the mask returned by `jd_scan_mods` (which already skips annotations at line 3289) for `is_non_sealed`, `is_sealed`, `is_final`, and `is_abstract` instead of re-scanning with `jd_has_kw` / `jd_has_non_sealed`.

### DECL-14 — `jc_type_access` not called on `extends`/`implements` clauses or type-parameter bounds
- **Location:** `engine/sem/java_decl.blood:443-460`, `3920-3921`, `3979`.
- **JLS rule:** §4.4, §6.6, §8.1.3.
- **Minimal Java repro:**
  ```java
  class Box<T> {}
  class Outer<T> {
      static class S extends Box<T> {}
      static <U extends T> void m() {}
      static class S2<U extends T> {}
  }
  ```
- **Expected:** `static-context` error referencing outer non-static type variable `T` on `S`, `m`, and `S2`.
- **Actual:** `jc_decl:457` and `jc_tparams_check:3979` call only `jc_type_check`, never `jc_type_access` (and `jc_decl:469-476` checks access only on the outer `bt.r`, not its type arguments).
- **Minimal fix proposal:** Call `jc_type_access` on `extends`/`implements` type ranges (with `c.class = me_ref.sym` or passing the static flag of `me_ref` / the method) and on type-parameter bound ranges (preserving the enclosing method's `c.static_` state instead of always setting `c.class = scope_sym` with default `c.static_`).

### DECL-15 — Implicit `super()` private-constructor check relies on stale `q.at_sym`
- **Location:** `engine/sem/java_decl.blood:2077`, interacting with `engine/sem/java_over.blood:548-556`.
- **JLS rule:** §6.6.1, §8.8.7.
- **Minimal Java repro:**
  ```java
  class Base { private Base() {} }
  class Sub extends Base {}
  ```
- **Expected:** `missing-super-ctor` on `Sub` (`Base()` has `private` access and `Sub` is a sibling, not a nestmate).
- **Actual:** `jc_decl:2077` calls `q.java_open(cx.file, sup_r, cy, false)` without setting `q.at_sym = me_ref.sym`. In `java_over.blood:552`, when `q.at_sym == NONE` (or still holds `Base` from checking `Base` previously), `java_open` returns `true` for same-file `private` constructors, suppressing `missing-super-ctor`.
- **Minimal fix proposal:** Save/set `q.at_file = cx.file; q.at_sym = me_ref.sym` around the `java_open` call at line 2077 (or check `q.jd_top(me_ref) == q.jd_top(sup_r)` directly for `S_PRIVATE`).

### DECL-16 — Missing `jd_same_pkg_chain` check in `jc_decl` override and erasure-clash loops
- **Location:** `engine/sem/java_decl.blood:895`, `924`, `1125`, `1867`, `1917`, `1956`.
- **JLS rule:** §8.2, §8.4.8.1 (package-private members are not inherited across an intermediate class in another package).
- **Minimal Java repro:**
  ```java
  // package p1
  public class A { void f() {} }
  // package p2
  public class B extends p1.A {}
  // package p1
  public class C extends p2.B {
      @Override void f() {}
  }
  ```
- **Expected:** `bad-override` on `C.f()` (`B` does not inherit `A.f()`, so `C.f()` does not override it).
- **Actual:** All six loops check only `spkg != my_pkg` (`p1 == p1`), treating `A.f()` as inherited and overridden by `C.f()`. (Sibling commit `d4b89a4c` added `jd_same_pkg_chain` only to `jc_access`.)
- **Minimal fix proposal:** Reuse `jd_same_pkg_chain(me_ref, sup_r, spkg, 0)` in all six loops when `sy.flags & (S_PUBLIC | S_PROTECTED) == 0 && sy0.kind != K_INTERFACE`.

### DECL-17 — `duplicate-interface-args` and `jc_sam_exact` miss raw+parameterized, wildcards, and raw supertype erasure
- **Location:** `engine/sem/java_decl.blood:522-534`, `4025-4037`, `4592`, `4609`.
- **JLS rule:** §4.4, §4.8, §8.1.5, §9.1.3.
- **Minimal Java repro:**
  ```java
  interface I<T> {}
  class C1 implements I<String>, I {}
  class C2 implements I<?>, I<String> {}
  class C3<T extends I<String> & I> {}

  class RawBase<X> implements I<X> {}
  class Sub extends RawBase implements I<String> {} // leaks <X> in diagnostic
  ```
- **Expected:** `duplicate-interface-args` on `C1`, `C2`, `C3`, and `Sub` (reporting raw `I` vs `I<String>`, not `<X>` vs `<String>`).
- **Actual:**
  - Lines 529 and 4032 skip `if it.args.len() == 0 { continue }`, missing parameterized-vs-raw clashes (`C1`, `C3`).
  - Lines 533 and 4036 require `prev.args[j].w == 0 && it.args[j].w == 0`, missing wildcard-vs-type and incompatible-wildcard clashes (`C2`).
  - Lines 525 and 4028 (and `jc_sam_exact` lines 4592, 4609) substitute `b.args` into `q.line(blid).kin[ki].args` without checking whether `b` is raw (`b.args.len() == 0 && tparams.len > 0`), unlike `java_line` (`engine/sem/java.blood:818-823`). This leaks `b`'s uninstantiated type variable `<X>` into diagnostics and `jc_sam_exact` candidates.
- **Minimal fix proposal:** Treat `b.args.len() == 0 && q.w.x.sym(b.r).tparams.len > 0` as raw (erased supertype `args = []`) in lines 525, 4028, 4592, and 4609. Record raw interface entries (`args.len() == 0`) in `seen_gen` for generic interfaces and reject raw vs parameterized. Compare wildcard flags/bounds (`w`) in lines 533 and 4036.

### DECL-18 — Residual erasure-clash gaps outside `df68b1c2`
- **Location:** `engine/sem/java_decl.blood:1700`, `1735`, `1815-1821`, `1882`, `1929-1930`.
- **JLS rule:** §8.4.2, §8.4.8.3, §8.4.8.4, §9.4.1.
- **Minimal Java repro:**
  ```java
  interface I1 {}
  interface I2 {}
  class Both implements I1, I2 {}
  interface Gen<A extends I1, B extends I2> { void f(A a); void f(B b); }
  interface SubI extends Gen<Both, Both> {}

  abstract class AbsConc<A extends I1, B extends I2> {
      abstract void f(A a);
      void f(B b) {}
  }
  abstract class SubAbsConc extends AbsConc<Both, Both> {}

  class Chained {
      <A extends String, B extends A> void m(B x) {}
      <X extends String> void m(X x) {}
  }

  class GenMethod { <T> void f(java.util.List<T> x) {} }
  class SubGen extends GenMethod { void f(java.util.List<String> x) {} }

  class ArrBase<T> { void f(T[] x) {} }
  class ArrSub extends ArrBase<String> { void f(Object[] x) {} }
  class TvSub<U> extends ArrBase<String> { void f(U[] x) {} }
  ```
- **Expected:** `erasure-clash` on each collision.
- **Actual:**
  - Line 1700 checks only `y.kind == K_CLASS`, skipping `K_INTERFACE` and `K_ENUM`.
  - Line 1735 skips `a_abs != q.java_abstract(sm[b_i].r)`, missing abstract-vs-concrete collisions within one generic supertype.
  - Lines 1815–1821 (`same_tv`) read only `bi[0].r` when `bi[0].k == TY_INST`, failing to unwrap chained `TY_VAR` bounds (`B extends A`, `A extends String`).
  - Line 1882 requires `my.tparams.len == 0 && sy.tparams.len == 0`, missing non-generic `f(List<String>)` vs generic `<T> f(List<T>)`.
  - Lines 1929–1930 check only `TY_INST`-vs-`TY_INST` and same-`me_ref` `TY_VAR`-vs-`TY_VAR`, missing `TY_VAR`-vs-`TY_INST`, method-level `TY_VAR` owners, and array layers (`T[]` vs `Object[]`).
- **Minimal fix proposal:** Broaden line 1700 to `K_CLASS || K_INTERFACE || K_ENUM`; drop the `a_abs != ...` filter at line 1735; unwrap `TY_VAR` bound chains in lines 1815–1821 (with a depth cap); handle `my.tparams.len == 0 && sy.tparams.len > 0` at line 1882 (checking parameter identity rather than raw erasure only); and unwrap matching array layers plus compare `TY_VAR`-vs-`TY_INST` / distinct `TY_VAR` owners at lines 1929–1930.

### DECL-19 — `jd_implements` fails to unwrap array layers; `conc` includes `me`'s `private` methods
- **Location:** `engine/sem/java_decl.blood:326-330`, `663`.
- **JLS rule:** §8.1.1.1, §8.4.8.1.
- **Minimal Java repro:**
  ```java
  interface ArrConsumer<T> { void accept(T[] xs); }
  class Wrong implements ArrConsumer<Integer> {
      public void accept(Object[] xs) {}
  }

  abstract class A { abstract void f(); }
  class B extends A { private void f() {} }
  ```
- **Expected:** `not-abstract` on `Wrong`; `not-abstract` (in addition to `weaker-access`) on `B`.
- **Actual:**
  - In `jd_implements:327`, `cs[0]` (`Object[]`) and `as[0]` (`Integer[]`) are `TY_BUILTIN` (`"array"`), not `TY_INST`, so the mismatch is missed and `Wrong` passes.
  - At line 663, `me`'s own methods skip `S_STATIC | S_ABSTRACT` but omit `S_PRIVATE` (unlike line 675 for supertypes and line 4684 in `jc_check_anon`), so `B`'s `private void f()` satisfies `A.f()` in `conc`.
- **Minimal fix proposal:** Unwrap matching `is_b("array")` layers before comparing `k == TY_INST` in `jd_implements:327`; add `S_PRIVATE` to the skip mask at line 663.

### DECL-20 — `jc_type_check` skips arrays of parameterized types and `? super` wildcard bounds
- **Location:** `engine/sem/java_decl.blood:2416`, `2489`.
- **JLS rule:** §4.5, §4.5.1.
- **Minimal Java repro:**
  ```java
  import java.util.List;
  class Box<T extends Number> {}
  class C {
      List<int>[] a;
      List<String, Integer>[] b;
      Box<String>[] c;
      Box<? super String> d;
  }
  ```
- **Expected:** `primitive-type-arg` on `a`, `wrong-type-args` on `b`, `type-arg-bound` on `c` and `d`.
- **Actual:** Line 2416 returns early whenever `gt != b - 1`, which triggers on any trailing `[]` (even though line 2446 strips array layers via `while ty.is_b("array")`). Line 2489 skips `W_SUPER` and `W_LOWER` wildcard bounds.
- **Minimal fix proposal:** Strip trailing `[]` / `@Ann []` tokens (or `...`) from `b` before checking `gt != b - 1` at line 2416. For `? super S` at line 2489, check `S` against `T`'s upper bound `bd` using the same rule as exact type arguments (`java_goes(bd, S) != MISFIT`).

### DECL-21 — `@FunctionalInterface` accepted on `@interface`
- **Location:** `engine/sem/java_decl.blood:1219`.
- **JLS rule:** §9.6, §9.8.
- **Minimal Java repro:**
  ```java
  @FunctionalInterface
  @interface Ann { int value(); }
  ```
- **Expected:** `not-functional` error (`@FunctionalInterface` may not annotate an annotation interface, even though `@Target(ElementType.TYPE)` permits placement syntactically).
- **Actual:** Line 1219 checks only `if y.kind != K_INTERFACE`, missing `|| is_ann_type`.
- **Minimal fix proposal:** Change line 1219 to `if y.kind != K_INTERFACE || is_ann_type`.

### DECL-22 — Annotation declaration gaps (`Object`/`Annotation` clashes, cycle `visited` set, raw-byte header scans)
- **Location:** `engine/sem/java_decl.blood:2834-2852`, `2864-2899`, `2964-2965`, `3089-3113`, `3191-3226`.
- **JLS rule:** §9.6.1, §9.6.3, §9.6.4.
- **Minimal Java repro:**
  ```java
  @interface Bad1 { String toString(); }
  @interface Bad2 { Object clone(); }
  @interface Bad3 { Class<? extends java.lang.annotation.Annotation> annotationType(); }

  // @Documented @Retention(RetentionPolicy.RUNTIME) inside a comment fools jd_parse_* / text_in
  /** Not actually @Documented */
  @interface Container { Rep[] value(); }
  ```
- **Expected:** Errors on `Bad1`, `Bad2`, and `Bad3` (annotation elements may not be override-equivalent with any `public` or `protected` method of `Object` or `java.lang.annotation.Annotation`); comments in headers must not affect `@Repeatable` meta-annotation checks.
- **Actual:**
  - Matching signatures against `Object.toString()` / `Annotation.annotationType()` pass `incompatible-return`, and `Object.clone()` is skipped at line 923.
  - `jd_ann_has_cycle` (`2834-2852`) has no `visited` set, so a mutual cycle not containing `target` recurses to `depth > 16` with potential exponential blowup.
  - `text_in(chdr, b"Documented")`, `text_in(chdr, b"Inherited")`, `jd_parse_retention`, and `jd_parse_targets` scan raw UTF-8 header bytes, matching text inside comments.
- **Minimal fix proposal:** In `jc_check_ann_decl`, reject elements matching `hashCode()`, `toString()`, `clone()`, `finalize()`, `getClass()`, `notify()`, `notifyAll()`, `wait()`, `equals(Object)`, or `annotationType()`. Pass a `Set<Ref>` `visited` set in `jd_ann_has_cycle`. Parse `@Documented`, `@Inherited`, `@Retention`, and `@Target` from lexed tokens (skipping comments) rather than raw header bytes.

---

## Low-Severity Findings

### DECL-23 — Missing `sealed` / `permits` restricted type names; un-gated `yield` / `record` / `@SafeVarargs` `private`
- **Location:** `engine/sem/java_decl.blood:368`, `862`, `3947`.
- **JLS rule:** §3.9, §8.1, §9.6.4.7.
- **Details:**
  - Lines 368 and 3947 reject `var` (gated on `java_ver >= 10`), `yield`, and `record`, but omit `sealed` and `permits` (restricted type names as of Java 17).
  - `yield` (Java 14+) and `record` (Java 16+) are rejected unconditionally even when `0 < java_ver < 14` (or `< 16`).
  - Line 862 accepts `@SafeVarargs` on `private` instance methods even when `0 < java_ver < 9` (Java 9 added `private` support).
- **Minimal fix proposal:** Gate `yield` on `java_ver == 0 || java_ver >= 14`, `record` on `java_ver == 0 || java_ver >= 16`, add `sealed`/`permits` gated on `java_ver == 0 || java_ver >= 17`, and reject `private` (without `static`/`final`) `@SafeVarargs` when `0 < java_ver < 9`.

### DECL-24 — `private` subclass method hiding/clashing emits wrong diagnostic code/message
- **Location:** `engine/sem/java_decl.blood:898-900`.
- **JLS rule:** §8.4.8.2, §8.4.8.3.
- **Details:** For `class Base { public void f() {} } class Sub extends Base { private static void f() {} }`, `class Base { public static void f() {} } class Sub extends Base { private void f() {} }`, or `class Base { public final void f() {} } class Sub extends Base { private void f() {} }`, line 899 emits `weaker-access` instead of `override-static` or `override-final` (still an error, imprecise diagnostic).
- **Minimal fix proposal:** Check `m_static != s_static` (`override-static`) and `sy.flags & S_FINAL != 0` (`override-final`) before falling through to `weaker-access`.

### DECL-25 — Minor sealed diagnostic wording / early break & record accessor checks gated on known types
- **Location:** `engine/sem/java_decl.blood:557`, `584-585`, `1460-1470`.
- **JLS rule:** §8.1.6, §8.10.3.
- **Details:**
  - Line 557 reports `"sealed, non-sealed or final modifiers expected"` even for an interface (where `final` is illegal).
  - Line 584 reports `"must directly extend $me_name"` even when `me_name` is a sealed interface, and line 585 `break`s after the first invalid `permits` entry.
  - Lines 1466–1470 (`weaker-access` and `override-static` on explicit record accessors) are nested inside `if rt.known() && ct.known() && !q.doubt`, so an unresolved component or return type suppresses both errors.
- **Minimal fix proposal:** Vary wording on `y.kind == K_INTERFACE`, remove the early `break` at line 585 if reporting all invalid `permits` entries is desired, and move the `S_PUBLIC` / `S_STATIC` checks outside the `rt.known() && ct.known()` guard.

---

## False Alarms Checked & Confirmed Correct

The following cases were audited and verified **not** to be bugs in base `6bcdb06d`:

1. **`raw_ok` with same raw type (`List` overriding `List<String>`)** — `java_is_sub(a, b)` starts with `if a == b { return true }` (`engine/sem/java.blood:939`), so line 1035 properly permits JLS §8.4.5 unchecked raw return overrides (e.g. `List` or `ArrayList` overriding `List<String>`).
2. **`Object` `final` methods (`getClass`, `notify`, `notifyAll`, `wait`)** — `java_line` always appends `java.lang.Object` to `kin_r` when loaded (`engine/sem/java.blood:830-834`), so line 1000 enforces `override-final` for them even though `jd_is_object_method` (`java_decl.blood:38-45`) only lists `hashCode`, `toString`, `clone`, `finalize`, and `equals`.
3. **Enum constructor modifiers** — `jc_method_mods:3441` allows only `JM_PRIVATE` (and no explicit modifier, which is implicitly `private`), rejecting `public`, `protected`, `static`, `final`, `abstract`, `synchronized`, `native`, and `strictfp` per JLS §8.9.2.
4. **Constructor illegal modifiers** — `jc_method_mods:3441` excludes `synchronized`, `native`, `abstract`, `static`, `final`, and `strictfp` on constructors, so lines 3442–3447 reject them per JLS §8.8.3.
5. **`private` interface method matching superinterface `default` method** — `java_decl.blood:880` skips `K_INTERFACE`, matching JLS §9.4.1.1 (`private` interface methods do not override).
6. **Interfaces declaring `clone()` or `finalize()`** — `java_decl.blood:923` skips non-`public` `Object` methods inside interfaces, matching JLS §9.4.1.
7. **`jd_is_iface_object_method` method set** — `java_decl.blood:27-35` checks exactly `hashCode()`, `toString()`, and `equals(Object)`, matching JLS §9.8 (`clone`/`finalize` are `protected` and count as abstract methods in functional interfaces).
8. **Cycle detection with enclosing types** — `jd_direct_deps` (`java_decl.blood:147-206`) pushes enclosing types of referenced nested types (catching `class A extends B { static class B {} }`), ignores type arguments and annotation arguments, and permits `class A { static class B extends A {} }`.
9. **Extending an `enum` or `java.lang.Enum`** — `java_decl.blood:481-485` rejects both `cannot-inherit-final` and `extend-enum`.
10. **Record modifiers & banned members** — `jc_type_mods:3350` rejects `abstract`/`sealed`/`non-sealed`; `jc_decl:1363` rejects instance fields; `jc_decl:1367` rejects instance initializers; `jc_method_mods:3493` rejects `native` methods.
11. **Record component named `equals`** — JLS §8.10.1 bans only the 8 zero-arg `Object` methods (`clone`, `finalize`, `getClass`, `hashCode`, `notify`, `notifyAll`, `toString`, `wait`), matching `java_decl.blood:1321`.
12. **Record compact/canonical constructor sharing `seen_canon` & access check** — lines 1376/1410 prevent declaring both, and lines 1380/1414 enforce at-least-record accessibility (per JLS §8.10.4.2, an omitted access modifier on a compact constructor gives package access, not the record's access).
13. **`non-sealed` on indirect subclass of a `sealed` class** — `has_sealed_parent` (line 548) inspects direct bases only, matching JLS §8.1.1.2.
14. **`@SafeVarargs` on non-`final` method in a `final` class** — JLS §9.6.4.7 requires the method declaration itself to be `final`, `static`, or `private`, matching line 862.
15. **Superclass `abstract` method winning over interface `default` method** — `java_decl.blood:1578-1582` adds abstract superclass methods to `cls_ms`, matching JLS §8.4.8 / §9.4.1 (superclass declarations take precedence over interface defaults).
16. **Interface/class inheriting two methods with conflicting `throws`** — legal in Java (e.g. `abstract class C implements I1, I2 {}` with `IOException` vs `SQLException`); not falsely rejected.
17. **Annotation interface element bodies** — `jc_decl:2026-2043` rejects bodies on `@interface` elements (`y.kind == K_INTERFACE`).
18. **Type-parameter edge cases** — `<T extends FinalClass>` (legal, warning only), forward references `<T extends U, U extends String>`, recursive bounds `<T extends Comparable<T>>`, and method `<T>` shadowing class `<T>` are all allowed without false positives.
19. **Local type `static` modifier** — `jc_type_mods:3360` does not grant `JM_STATIC` to local types (JLS §14.3).
20. **Anonymous subclass of cross-package `protected` constructor** — `jc_access:2641` permits `new ProtectedBase() {}` across packages per JLS §6.6.2.1.
21. **Parameterized outer selecting static member type / raw outer selecting parameterized inner type** — enforced at `jc_type_check:2393` and `2398` (JLS §4.5, §4.8).
22. **`jd_has_throws` against annotation arguments** — `throws` is a reserved keyword, so `java_decl.blood:3523-3543` cannot false-match an annotation element identifier.
23. **Primitive widening / boxing / `void` vs `Void` return overrides** — rejected at `java_decl.blood:1018-1020`.
24. **Synthesized record accessors vs explicit accessor duplicate check** — `own_ms` (line 1770) iterates class body nodes only, so explicit `public int x()` never collides with the synthesized accessor.
25. **Record component overriding conflicting interface `default` methods** — line 1607 suppresses `default-conflict` when `ya.pmax == 0 && rec_hs.contains(ya.h)`.
26. **Diamond `default` conflict shadowing** — lines 1587–1600 keep only maximal superinterface declarations, avoiding false conflicts on `class C implements A, B` when `B extends A`.
27. **`conc_sup` abstract-method optimization** — lines 637–655 skip abstract methods inherited through a concrete superclass.
28. **Member class of an interface in inner-superclass check** — `java_decl.blood:2117` skips `sup_py.kind == K_INTERFACE`, matching JLS §9.5 (implicitly `static`).
