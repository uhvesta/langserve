# Java Relation, Scope, Visibility & Override Audit

Audit scope (base commit `6bcdb06d`):
- `engine/sem/relate.blood` (`implementations`, `java_same_override`, `java_overrides`, `subtypes`)
- `engine/sem/scope.blood` (`find_local`, `nearest_local`, `Q.name`, `Q.global`, `Q.member`)
- Java visibility, shadowing/hiding, `protected` access, import precedence, and override/erasure helpers invoked by the above:
  - `engine/sem/java.blood` (`java_line`, `java_member_of`, `java_here`, `java_member_in`, `java_name`, `java_name_in`, constructor access)
  - `engine/sem/java_ty.blood` (`java_imports`, `java_psig_meta_compute`, `JPool.list`)
  - `engine/sem/java_over.blood` (`java_open`, `java_same_erased_d`, `java_prot_ok`, `java_method_in`, `java_fun`, `java_hides`, `java_same_params`, `java_same_params_j`)
  - `engine/sem/java_decl.blood` (`java_access_rank`, supertype header access, override/hiding checks, `jd_enclosing_is_sub`, `jc_access`, `jc_type_access`)
  - `engine/sem/java_check.blood` (`J_MREF`, constructor method-reference `prot_ok`)

Note: There are no `engine/sem/java_relate.blood` or `engine/sem/java_scope.blood` files in this repository; Java relation and scoping logic lives in the shared `relate.blood` / `scope.blood` files and the `java*.blood` modules listed above.

All analysis is based strictly on the Java Language Specification (JLS §4.6, §6.3–§6.6, §7.5, §8.2–§8.5, §9.3, §15.12–§15.13) and codebase inspection.

---

## Summary of Real Bugs

| # | Severity | Area | Location | JLS Rule |
|---|----------|------|----------|----------|
| 1 | High | Override / package access | `engine/sem/relate.blood:49,63-81` | §8.4.8.1 |
| 2 | High | Override / subsignature | `engine/sem/relate.blood:63-81` | §8.4.2, §8.4.8.1 |
| 3 | Medium | Override / enclosing type args & unknowns | `engine/sem/relate.blood:70-77` | §8.1.3, §8.4.2, §8.4.8.1 |
| 4 | High | Erasure of `TY_VAR`-bounded type vars | `engine/sem/java_over.blood:757,760` | §4.6 |
| 5 | High | Package-private inheritance via caller pkg | `engine/sem/java_over.blood:557-558`, `engine/sem/java_decl.blood:2606,2631-2636` | §8.2, §6.6.1 |
| 6 | High | `protected` receiver-type rule in overload pick | `engine/sem/java_over.blood:1508-1512,2322-2340` | §6.6.2.1, §15.12.2.1 |
| 7 | High | `protected` check skipped for `TY_VAR` & `J_MREF` | `engine/sem/java_decl.blood:2659`, `engine/sem/java_check.blood:1494-1503` | §6.6.2.1, §15.13.1 |
| 8 | High | Missing `protected` check on member types | `engine/sem/java_decl.blood:2804-2814,472-476` | §6.6.1, §6.6.2.1 |
| 9 | Medium | `java_member_of` wrong subtype check | `engine/sem/java.blood:1150-1155` | §6.6.2.1, §6.5.2 |
| 10 | High | `static` class method allowed vs interface method | `engine/sem/java_decl.blood:993-999` | §8.4.8.2 |
| 11 | High | `java.lang.*` shadows explicit on-demand imports | `engine/sem/java.blood:1849-1853` | §7.5.2, §6.5.5.1 |
| 12 | High | Silent first-win on conflicting imports | `engine/sem/java.blood:1821-1843`, `engine/sem/java_ty.blood:1032-1034` | §7.5.1, §7.5.3 |
| 13 | High | Static imports admit non-`static` members | `engine/sem/java.blood:1839,1898` | §7.5.3, §7.5.4 |
| 14 | Medium | Obscuring & weak-hit bugs in imports/scopes | `engine/sem/java.blood:1719,1757,1770,1877-1886,1903-1910` | §6.4.2, §6.5.2, §7.5.2–§7.5.4 |
| 15 | High | `TY_TYPE` skips hiding instance field for static field | `engine/sem/java.blood:1209-1227,1242` | §8.3, §6.5.6.2 |
| 16 | Medium | `spare` guard blocks across namespaces | `engine/sem/java.blood:1207` | §6.4.2, §8.2, §8.3, §8.5 |
| 17 | High | Declaration-order `kin_r` returns hidden superinterface field/type | `engine/sem/java.blood:799-829,1201-1248` | §8.3, §9.3, §6.5.6.2 |
| 18 | Medium | `java_fun` filters by arity before shadowing | `engine/sem/java_over.blood:2401-2418,2441-2500` | §6.4.1, §15.12.1 |
| 19 | Low | `implementations` matches member types for fields | `engine/sem/relate.blood:20-27` | N/A (relation query) |

Minor edge case also noted: `engine/sem/java_ty.blood:1027` + `engine/sem/java.blood:1867` (`import a.Outer.*;` is not searched as a type when a package `a.Outer` also exists in the workspace index).

---

## Real Bugs (Detailed)

### Bug 1 — `java_same_override` treats package-private methods in different packages as overrides
- **Location:** `engine/sem/relate.blood:49,63-81`
- **JLS rule:** §8.4.8.1 (Overriding by Instance Methods). A method `mC` in class `C` overrides a method `mA` in superclass `A` only if `mA` is `public`, `protected`, declared with package access in the same package as `C`, or `mC` overrides an intermediate method `m'` that overrides `mA`.
- **Minimal Java repro:**
  ```java
  // package p1
  public class Base { void m() {} }

  // package p2
  public class Sub extends p1.Base { void m() {} }
  ```
- **Expected:** `java_same_override(Sub.m, Base.m)` returns `false`, and `implementations(Base.m)` does not include `Sub.m`.
- **Actual:** Line 49 only rejects `S_PRIVATE | S_STATIC`. `Sub.m` and `Base.m` are reported as overriding even though they are in different packages with package access.
- **Minimal fix proposal:** If `super_m` is declared with package access (`sup_y.flags & (S_PUBLIC | S_PROTECTED | S_PRIVATE) == 0`) in a class (not an interface) and `pkg(sub_own) != pkg(sup_own)`, return `false` unless an intermediate supertype `mid` along `sub_own`'s hierarchy (`sub_own <: mid <: sup_own`, `pkg(mid) == pkg(sup_own)`) overrides `super_m` with a method accessible to `sub_own` (or conservatively check package equality first when there is no intermediate override).

---

### Bug 2 — `java_overrides` checks erased equality instead of JLS §8.4.2 subsignature
- **Location:** `engine/sem/relate.blood:63-81`
- **JLS rule:** §8.4.2 (Method Signature) and §8.4.8.1. `S1` is a *subsignature* of `S2` iff either `S1` and `S2` have the *same signature* (same name, same number of type parameters with equivalent bounds, and identical parameter types modulo alpha-renaming) OR `S1` is the *erasure* of `S2`.
- **Minimal Java repro:**
  ```java
  import java.util.List;

  class Base {
      <T> void f(List<T> x) {}
      void g(List<String> x) {}
  }
  class Sub extends Base {
      <U extends Number> void f(List<U> x) {} // name clash, not override
      <T> void g(List<T> x) {}                // name clash, not override
  }

  class GBase<T> { void h(List<T> x) {} }
  class GSub extends GBase<String> {
      void h(List<Integer> x) {}              // name clash, not override
  }
  ```
- **Expected:** `java_same_override` returns `false` for `Sub.f`/`Base.f`, `Sub.g`/`Base.g`, and `GSub.h`/`GBase.h`.
- **Actual:** `java_overrides` never compares method type-parameter arities/bounds or parameterized type arguments; it calls `q.java_same_erased(a, b)` unconditionally, returning `true` for all three pairs.
- **Minimal fix proposal:** Before comparing erasures, check whether `sub_m` declares method type parameters: if `sub_m` is generic, require the same type-parameter count and equivalent bounds as `super_m`, and compare alpha-renamed un-erased parameter types; if `sub_m` is non-generic, allow either exact parameterized match (when `super_m` is non-generic) or exact match against the erasure of `super_m`'s substituted parameter list.

---

### Bug 3 — `java_overrides` omits outer-class type-parameter substitution and skips unknown parameters
- **Location:** `engine/sem/relate.blood:70-77`
- **JLS rule:** §8.1.3 (Inner Classes and Enclosing Instances), §8.4.2, §8.4.8.1.
- **Minimal Java repro:**
  ```java
  class Outer<T> {
      class Base { void f(T x) {} }
  }
  class Sub extends Outer<String>.Base {
      void f(String x) {}
  }
  ```
- **Expected:** `Sub.f(String)` overrides `Outer<String>.Base.f(T)` because the inherited parameter type is `String`.
- **Actual:** Line 76 calls `java_subst(sup_ps[k], sup_own, sup_args)` using only `sup_own`'s own type arguments (empty for `Base`), leaving `T` uninstantiated so it erases to `Object` and fails to match `String`. In addition, line 77 (`if !a.known() || !b.known() { continue }`) silently treats any unresolved parameter as matching, allowing unrelated overloads to appear as overrides when a type is missing.
- **Minimal fix proposal:** Reuse `q.java_seen(JCand { r: super_m, args: sup_args })` (or apply `java_outer_towner` + `java_foreign` as in `engine/sem/java_over.blood:692-702`) for `sup_ps`, and return `false` when `!a.known() || !b.known()` instead of `continue` (or avoid memoizing uncertain results).

---

### Bug 4 — `java_same_erased_d` short-circuits to `true` when either type variable's bound is a `TY_VAR` or unknown
- **Location:** `engine/sem/java_over.blood:757,760`
- **JLS rule:** §4.6 (Type Erasure). The erasure of a type variable is the erasure of its leftmost bound, computed recursively.
- **Minimal Java repro:**
  ```java
  class A<T extends String, U extends Number, V extends U> {
      void f(T t) {}
      void f(V v) {} // |T| = String, |V| = |U| = Number
  }
  ```
- **Expected:** `java_same_erased(T, V)` returns `false`.
- **Actual:** Line 757 checks `if (ua.len() > 0 && ua[0].k == TY_VAR) || (ub.len() > 0 && ub[0].k == TY_VAR) { return true }`, immediately returning `true` without recursing into `ua[0]`/`ub[0]`. Line 760 similarly returns `true` if `!ea.known() || !eb.known()`, inconsistent with line 752 returning `false`. This corrupts overload merging (`java_merge`/`java_merge_j`), override checks, and erasure-clash diagnostics.
- **Minimal fix proposal:** Remove the early `return true` at line 757 so `java_same_erased_d(ea, eb, depth + 1)` recurses normally (guarded by `depth > 8` and cycle protection if needed), and change line 760 to `return false`.

---

### Bug 5 — `java_open` and `jc_access` check caller's package instead of receiver class's package for package-private inheritance
- **Location:** `engine/sem/java_over.blood:557-558` and `engine/sem/java_decl.blood:2606,2631-2636`
- **JLS rule:** §8.2 (Class Members) and §6.6.1. A class `B` in package `p2` does **not** inherit package-private fields or methods from superclass `A` in package `p1`; therefore they are not members of `B`, even when code in package `p1` accesses `b.x` or `b.f()`.
- **Minimal Java repro:**
  ```java
  // package p1
  public class A {
      int x = 1;
      void f() {}
  }

  // package p2
  public class B extends p1.A {}

  // package p1
  public class Caller {
      int test(p2.B b) {
          b.f();      // compile error: p1.A.f() is not inherited by p2.B
          return b.x; // compile error: p1.A.x is not inherited by p2.B
      }
  }
  ```
- **Expected:** Neither `x` nor `f` is found as a member of `p2.B` (or a package-access error is reported).
- **Actual:** `java_open(p1.Caller, p1.A, y, true)` compares `pkg(from)` (`p1`) with `pkg(r)` (`p1`) and returns `true`. `jc_access` computes `same_pkg` from `cx.file` (`p1`) vs `decl_r.file` (`p1`) and allows both accesses.
- **Minimal fix proposal:** For inherited lookups (`inherited == true` in `java_open`, or when `recv_ty.k == TY_INST && recv_ty.r != decl_r` in `jc_access`), require the package-private member's package to match the receiver class's package (and, for multi-level inheritance across packages, require no intermediate package boundary between the declaring class and receiver class without an accessible override).

---

### Bug 6 — `java_prot_ok` and `java_method_in` ignore the receiver-type restriction for cross-package `protected` instance members
- **Location:** `engine/sem/java_over.blood:1508-1512,2322-2340`
- **JLS rule:** §6.6.2.1 (Details on `protected` Access) and §15.12.2.1 (Identify Potentially Applicable Methods). Inside subclass `S` in package `p2`, a `protected` instance member of superclass `C` in package `p1` is accessible only if the qualifying expression's type is `S` or a subtype of `S`.
- **Minimal Java repro:**
  ```java
  // package p1
  public class Base {
      protected void f(String s) {}
      public void f(Object o) {}
  }

  // package p2
  public class Sub extends p1.Base {
      void test(p1.Base b) {
          b.f("hi"); // valid Java: MUST resolve to public Base.f(Object)
      }
  }
  ```
- **Expected:** `Base.f(String)` is not accessible through receiver type `p1.Base` inside `p2.Sub`, so overload selection excludes it and picks `public Base.f(Object)` with no error.
- **Actual:** `java_prot_ok` accepts no receiver type and returns `true` whenever `jd_enclosing_is_sub(Sub, Base)` holds. Consequently, `closed` stays `false` in `java_method_in`, `Base.f(String)` is chosen as more specific, and `jc_access` emits a false `protected-access` error.
- **Minimal fix proposal:** Add a receiver-type parameter `recv_r: Ref` (or `Ty`) to `java_prot_ok` (for `y.flags & S_STATIC == 0` when called on an expression receiver). Verify that some enclosing class `S` of `at_sym` satisfies both `S <: r` and `recv_r <: S`. Pass `t` from `java_method_in` lines 2327 and 2332.

---

### Bug 7 — `jc_access` skips cross-package `protected` receiver-type check for `TY_VAR` receivers and is not called for `J_MREF`
- **Location:** `engine/sem/java_decl.blood:2659`, `engine/sem/java_check.blood:1494-1503`
- **JLS rule:** §6.6.2.1 and §15.13.1 (Compile-Time Declaration of a Method Reference).
- **Minimal Java repro:**
  ```java
  // package p1
  public class Base { protected void m() {} }

  // package p2
  public class Sub extends p1.Base {
      <T extends p1.Base> void f(T t) {
          t.m(); // error: T is not a subtype of Sub
      }
  }
  public class Unrelated {
      void g(p1.Base b) {
          Runnable r = b::m; // error: m() has protected access in Base
      }
  }
  ```
- **Expected:** Both `t.m()` and `b::m` report `protected-access`.
- **Actual:**
  - `jc_access` line 2659 returns early when `recv_ty.k != TY_INST`, skipping `TY_VAR` receivers entirely.
  - `java_check.blood:1494-1503` (`J_MREF`) never invokes `jc_access` on the resolved method reference target.
- **Minimal fix proposal:** In `jc_access`, when `recv_ty.k == TY_VAR`, check whether any bound of `recv_ty` is `S` or a subtype of `S` (and handle intersection types similarly). In `java_check.blood`, resolve the `J_MREF` target and pass it (plus receiver type when instance-qualified) to `jc_access`.

---

### Bug 8 — `jc_type_access` and supertype-header checks never enforce `S_PROTECTED` on member types across packages
- **Location:** `engine/sem/java_decl.blood:2804-2814` and `engine/sem/java_decl.blood:472-476`
- **JLS rule:** §6.6.1 and §6.6.2.1. A `protected` member type declared in package `p1` is inaccessible to unrelated classes in package `p2`.
- **Minimal Java repro:**
  ```java
  // package p1
  public class Base { protected static class Secret {} }

  // package p2
  public class Unrelated {
      p1.Base.Secret s; // error: Secret has protected access in Base
  }
  ```
- **Expected:** `protected-access` diagnostic on `p1.Base.Secret`.
- **Actual:** Both `jc_type_access` (lines 2804–2814) and the superclass/superinterface check (lines 472–476) check only `S_PRIVATE` and `(S_PUBLIC | S_PROTECTED | S_PRIVATE) == 0`, silently accepting `S_PROTECTED` types from unrelated classes in other packages.
- **Minimal fix proposal:** Add an `else if ty_sym.flags & S_PROTECTED != 0` branch (when `!same_pkg && ty_sym.parent != NONE`) checking `q.jd_enclosing_is_sub(me_ref, Ref { file: ty.r.file, sym: ty_sym.parent })` and reporting `protected-access` otherwise (and note `S_PROTECTED` constructors/nested types rules in `extends`/`implements` clauses per §6.6.2.1).

---

### Bug 9 — `java_member_of` tests `sub(t.r, r)` instead of `sub(r, decl_class)` when deciding if a protected field hides a member type
- **Location:** `engine/sem/java.blood:1150-1155`
- **JLS rule:** §6.6.2.1 and §6.5.2. In an ambiguous name `Base.Foo.x`, a `protected` instance field `Base.Foo` is accessible from another package only inside a subclass of `Base` (the declaring class), not inside a *superclass* of `Base`.
- **Minimal Java repro:**
  ```java
  // package p2
  public class Grand {
      int test() {
          return p1.Base.Foo.x; // Base extends Grand; Grand is NOT a subclass of Base!
      }
  }

  // package p1
  public class Base extends p2.Grand {
      protected int Foo;
      public static class Foo { public static int x = 1; }
  }
  ```
- **Expected:** Because `p2.Grand` is not a subclass of `p1.Base`, the protected field `Base.Foo` is inaccessible and `p1.Base.Foo` resolves to the public member type `Base.Foo`.
- **Actual:** Line 1153 checks `q.java_is_sub(t.r, r)` (`java_is_sub(p1.Base, p2.Grand)`), which is `true` because `Base` extends `Grand`. It returns the inaccessible field `Base.Foo` instead of the member type.
- **Minimal fix proposal:** Check `let decl = Ref { file: m.r.file, sym: y.parent }; if is_type_kind(q.w.x.sym(r).kind) && q.java_is_sub(r, decl) && q.java_is_sub(t.r, r) { return m }` (noting that a protected *instance* field accessed via a `TY_TYPE` name is still illegal as a static reference unless replaced by a member type).

---

### Bug 10 — `static` class method is allowed to hide/implement an instance method of a superinterface
- **Location:** `engine/sem/java_decl.blood:993-999`
- **JLS rule:** §8.4.8.2 (Hiding by Class Methods). If a class declares a `static` method `m` whose signature is a subsignature of an instance method `m'` in a superinterface, it is a compile-time error.
- **Minimal Java repro:**
  ```java
  interface I { void f(); }
  abstract class C implements I {
      public static void f() {} // compile error: overriding method is static
  }
  ```
- **Expected:** `override-static` compile error.
- **Actual:** Line 994 guards the error with `if sup_kind != K_INTERFACE`, silently skipping it for interface methods.
- **Minimal fix proposal:** Remove the `if sup_kind != K_INTERFACE` guard (interface `static` methods are already skipped at line 922, so any remaining match with `s_static == false` is an instance interface method).

---

### Bug 11 — Implicit `java.lang.*` shadows explicit on-demand imports
- **Location:** `engine/sem/java.blood:1849-1853`
- **JLS rule:** §7.5.2 (Type-Import-on-Demand Declarations) and §6.5.5.1. `java.lang.*` is an automatic type-import-on-demand with the **same** precedence as explicit `import p.*;` and `import static p.Outer.*;`. It must not shadow them.
- **Minimal Java repro:**
  ```java
  // package p
  public class String {}

  // package q
  import p.*;
  class Main {
      String s; // compile error: reference to String is ambiguous (p.String and java.lang.String)
  }
  ```
- **Expected:** `ambig = true` between `java.lang.String` and `p.String` (and similarly against `import static p.Holder.*;` containing `public static class Error {}`).
- **Actual:** `java_name_in` returns `java.lang.String` immediately at line 1852 without checking `type_stars` or `static_stars` (it only defers via `lang_fb` when `q.java_newer(r)` is `true`).
- **Minimal fix proposal:** Move the `JAVA_LANG` lookup into the on-demand import tier alongside `type_stars` and `static_stars` so any collision with a different accessible type marks `star_hit.ambig = true`.

---

### Bug 12 — Conflicting single-type and single-static imports silently pick the first import
- **Location:** `engine/sem/java.blood:1821-1843`, `engine/sem/java_ty.blood:1032-1034`
- **JLS rule:** §7.5.1 (Single-Type-Import) and §7.5.3 (Single-Static-Import).
  - Two single-type-imports naming different types with the same simple name are a compile-time error.
  - A single-type-import and a single-static-import naming different types with the same simple name are a compile-time error.
  - Two single-static-imports naming different static fields (or different static types) with the same simple name are a compile-time error when referenced ambiguously.
- **Minimal Java repro:**
  ```java
  // Case A
  import a.Foo;
  import static b.Bar.Foo; // Bar.Foo is a different static nested type
  class MainA { Foo x; }   // compile error: ambiguous

  // Case B
  import a.Foo;
  import b.Foo;            // compile error: a type with the same simple name is already defined

  // Case C
  import static a.X.VAL;
  import static b.Y.VAL;
  class MainC { int z = VAL; } // compile error: reference to VAL is ambiguous
  ```
- **Expected:** Ambiguity/conflict reported in all three cases.
- **Actual:**
  - `java_imports` (`java_ty.blood:1032-1034`) ignores any second `type_exact` entry for the same `alias_h`.
  - `java_name_in` (`java.blood:1826`) returns from `type_exact` without checking `static_exact` for a conflicting nested type.
  - `java_name_in` (`java.blood:1840`) returns on the first non-weak `static_exact` match without inspecting the remaining entries in `static_imps`.
- **Minimal fix proposal:** Store `type_exact` collisions (or check against `static_exact` for types) and iterate all `static_imps`, marking `ambig = true` when two distinct non-weak symbols in the same namespace (type vs variable) are found.

---

### Bug 13 — `static_exact` and `static_stars` in `java_name_in` admit non-`static` members
- **Location:** `engine/sem/java.blood:1839,1898`
- **JLS rule:** §7.5.3 and §7.5.4. Single-static-import and static-import-on-demand declarations import only `static` members.
- **Minimal Java repro:**
  ```java
  // package p
  public class A {
      public int inst = 1;
      public class Inner {}
  }

  // package q
  import static p.A.inst;
  import static p.A.*;
  class B {
      int f() { return inst; } // compile error: not a static member
      Inner i;                 // compile error: not a static member type
  }
  ```
- **Expected:** Non-`static` fields and non-`static` inner classes are ignored by static imports (note that `java_fun` at `engine/sem/java_over.blood:2470` already filters `S_STATIC`).
- **Actual:** `q.java_member_of(Ty { k: TY_TYPE, r: c }, h)` returns instance fields and non-`static` member types.
- **Minimal fix proposal:** After calling `java_member_of`, verify `hit.def == DEF_SYM && q.w.x.sym(hit.r).flags & S_STATIC != 0` (and for `TY_TYPE` static imports, handle enum constants / interface fields which are implicitly `static`, or check `owner.kind == K_INTERFACE || y.flags & S_STATIC != 0 || y.kind == K_VARIANT`).

---

### Bug 14 — Obscuring and weak-match precedence bugs in `java_name_in`
- **Location:** `engine/sem/java.blood:1719,1757,1770,1877-1886,1903-1910`
- **JLS rule:** §6.4.2 (Obscuring), §6.5.2 (Reclassification of Contextually Ambiguous Names), §7.5.2, §7.5.4.
- **Four sub-issues:**
  1. **`java.blood:1903-1910` (on-demand variable fails to obscure on-demand type):**
     ```java
     // package p: public class Foo { public static int x; }
     // package q: public class C { public static p.Foo Foo; }
     import p.*;
     import static q.C.*;
     class Main { void f() { int v = Foo.x; } } // Foo MUST be variable C.Foo
     ```
     `type_stars` sets `star_hit = p.Foo` (`star_is_type = true`). When `static_stars` finds field `C.Foo` (`cand_is_type = false`), line 1907 only checks `else if star_is_type == cand_is_type`, leaving `star_hit` as the type `p.Foo`.
  2. **`java.blood:1719` (pre-enclosing variable check ignores `static_stars`):**
     The early `want == NONE` check tests `q.java_imports(file).static_exact.contains(h)` only; a static field brought in by `import static q.C.*;` does not obscure a member type in an enclosing class.
  3. **`java.blood:1757,1770` (weak variable falsely obscures accessible member type):**
     ```java
     class Grand { private int Foo; }
     class Outer extends Grand {
         static class Foo { static int x = 1; }
         int g() { return Foo.x; } // Grand.Foo is inaccessible, NOT in scope!
     }
     ```
     Both lines check `if v.found() { return v }` instead of `if v.found() && !v.weak { return v }`, letting an inaccessible superclass field obscure `Outer.Foo`.
  4. **`java.blood:1877-1886,1904-1909` (inaccessible `weak` first star match blocks later accessible match):**
     ```java
     // pkg a: public class Outer { private static class Helper {} }
     // pkg b: public class Helper {}
     import a.Outer.*;
     import b.*;
     class Main { Helper h; } // MUST resolve to b.Helper
     ```
     On `si = 0`, `a.Outer.Helper` (`weak = true`) is stored in `star_hit`. On `si = 1`, `b.Helper` (`weak = false`) hits `!star_hit.weak && !cand.weak` (`false`) and is discarded, returning the inaccessible `a.Outer.Helper`.
- **Minimal fix proposal:**
  - In `java_name_in:1907`, when `want == NONE && star_is_type && !cand_is_type`, replace `star_hit` with `cand` (and set `star_is_type = false`).
  - Include `static_stars` (or defer member-type return until `VAR_ONLY` fallback completes) at line 1719.
  - Guard lines 1757 and 1770 with `&& !v.weak`.
  - In lines 1877–1886 and 1904–1909, if `star_hit.weak && !cand.weak`, replace `star_hit` with `cand`.

---

### Bug 15 — `java_member_in` skips a hiding instance field in favor of a superclass static field on `TY_TYPE` access (and suppresses ambiguity)
- **Location:** `engine/sem/java.blood:1209-1227,1242`
- **JLS rule:** §8.3 (Field Declarations / Hiding) and §6.5.6.2 (Qualified Expression Names). An instance field in a subclass **hides** a `static` field of the same name in a superclass, and an inherited instance field conflicts with an inherited interface `static` field.
- **Minimal Java repro:**
  ```java
  // Case A
  class Grand { public static int x = 1; }
  class Base extends Grand { public int x = 2; } // hides Grand.x
  class Sub extends Base {
      int f() { return Sub.x; } // error: non-static variable x cannot be referenced from a static context
  }

  // Case B
  interface I { int x = 1; }
  class Base2 { public int x = 2; }
  class Sub2 extends Base2 implements I {
      int f() { return Sub2.x; } // error: reference to x is ambiguous
  }
  ```
- **Expected:** Case A resolves `Sub.x` to `Base.x` (non-static error); Case B marks `Sub2.x` as ambiguous.
- **Actual:** Lines 1209–1227 detect `has_static_alt` and `continue` past `Base.x`, silently resolving `Sub.x` to `Grand.x`. Line 1242 skips ambiguity when `p1_static && !p2_static`, silently resolving `Sub2.x` to `I.x`.
- **Minimal fix proposal:** Remove lines 1209–1227 and line 1242 so field hiding and ambiguity follow JLS §8.3 regardless of `TY_TYPE` vs `TY_INST`.

---

### Bug 16 — `java_member_in` `spare` guard blocks inherited members across different namespaces
- **Location:** `engine/sem/java.blood:1207`
- **JLS rule:** §6.4.2, §8.2, §8.3, §8.5. A `private` field in `Base` is not inherited by `Sub` and cannot hide or obscure an inherited member type in `Grand`; similarly, a `private` method in `Base` cannot hide/override a `public` method, field, or member type in `Grand`.
- **Minimal Java repro:**
  ```java
  class Grand {
      public static class Foo { public static int x = 1; }
  }
  class Base extends Grand {
      private int Foo;
  }
  class Sub extends Base {
      int f() { return Foo.x; } // valid Java: Grand.Foo is inherited and NOT hidden by Base's private field
  }
  ```
- **Expected:** `Foo` in `Foo.x` resolves to `Grand.Foo`.
- **Actual:** With `want == NONE`, `java_here(Base, Foo, NONE, true)` sets `spare = Some(Base.Foo)` (`K_FIELD`, `rank = 0`). When visiting `Grand`, `java_shut(Base.Foo, Sub)` and `java_is_sub(Base, Grand)` are both `true`, so line 1207 `continue`s and blocks `Grand.Foo` (`K_CLASS`). The same occurs for `want == ANY_ARGC` when `sp.best` is a `private` method and `p.best` is a `public` field, type, or method.
- **Minimal fix proposal:** Restrict the `spare` guard at line 1207 to matching namespaces (e.g., both fields/consts/variants, or both types), never blocking a type with a field or any member with a `private` method.

---

### Bug 17 — Declaration-order `kin_r` causes `java_member_in` to return a hidden superinterface field or member type
- **Location:** `engine/sem/java.blood:799-829,1201-1248`
- **JLS rule:** §8.3, §9.3, §6.5.6.2. If `I2 extends I1` and `I2` declares a field or member type `x`, then `I2.x` hides `I1.x` regardless of the order in which `I1` and `I2` appear in `interface I3 extends I1, I2` (or `class C implements I1, I2`).
- **Minimal Java repro:**
  ```java
  interface I1 { Object x = "a"; }
  interface I2 extends I1 { String x = "b"; } // hides I1.x
  interface I3 extends I1, I2 {}
  class Main {
      String s = I3.x; // valid Java: I3.x is I2.x (type String)
  }
  ```
- **Expected:** `I3.x` resolves to `I2.x` with type `String` (no error).
- **Actual:** `java_line` builds `o.kin_r` in declaration-then-BFS order (`[I1, I2, Object]`). `java_member_in` hits `I1.x` at `k = 0`, scans `k2 = 1` (`I2.x`), sees `q.java_is_sub(I2, I1)` at line 1243 (so keeps `ambig = false`), and returns the hidden `I1.x` (type `Object`), producing a false `type-mismatch` error. The same happens for hidden member types `I1.T` vs `I2.T`.
- **Minimal fix proposal:** In `java_member_in` lines 1234–1248, when `q.java_is_sub(p2_own, p1_own)` is `true`, replace `hit` (and `p1_own`/`py`) with `p2` instead of keeping the supertype member (mirroring `java_merge` for methods).

---

### Bug 18 — `java_fun` filters by arity (`fits_count`) before stopping shadowing across enclosing scopes and static imports
- **Location:** `engine/sem/java_over.blood:2401-2418,2441-2500`
- **JLS rule:** §6.4.1 (Shadowing) and §15.12.1 (Compile-Time Step 1: Determine Class or Interface to Search). A class declaring *any* method named `m` shadows all methods named `m` in enclosing classes and static imports, even if the arities differ; likewise, a single-static-import of `m` shadows any static-import-on-demand of `m`.
- **Minimal Java repro:**
  ```java
  // Case A (enclosing scope)
  class Outer {
      void f(int a) {}
      class Inner {
          void f(int a, int b) {}
          void g() { f(1); } // compile error: Inner.f shadows Outer.f; wrong number of arguments
      }
  }

  // Case B (static imports)
  // package p: public class A { public static void f(int a, int b) {} }
  // package q: public class B { public static void f(int a) {} }
  import static p.A.f;
  import static q.B.*;
  class Main {
      void g() { f(1); } // compile error: A.f shadows B.f; wrong number of arguments
  }
  ```
- **Expected:** Search stops at `Inner` (Case A) and at `static_exact` (Case B), reporting a wrong-arguments error.
- **Actual:** `java_cands` filters by `fits_count(y, want)`, drops `f(int, int)`, and `java_fun` falls through to `Outer.f(int)` / `q.B.f(int)`.
- **Minimal fix proposal:** Before continuing past an enclosing type (or past `star == 0`), check whether an accessible method named `h` exists with *any* arity (`ANY_ARGC`); if so, stop searching outer scopes / `static_stars` (and report wrong-arguments via a weak hit).

---

### Bug 19 — `Q.implementations` matches nested member types for Java `K_FIELD`
- **Location:** `engine/sem/relate.blood:20-27`
- **Impact:** Relation query bug (not a type-check error).
- **Details:** Line 23 filters `if is_callable(v.kind) != is_callable(y.kind) { continue }`. When `y.kind == K_FIELD`, `is_callable(K_CLASS)` is `false == is_callable(K_FIELD)`, so a subclass declaring a nested class/interface/enum with the same name as a superclass field is returned as a field "implementation".
- **Minimal fix proposal:** For `y.kind == K_FIELD`, require `v.kind == K_FIELD` (or `v.kind == y.kind`).

---

## Minor Note

- **`engine/sem/java_ty.blood:1027` & `engine/sem/java.blood:1867` (`import a.Outer.*;` vs subpackage `a.Outer`):** `not_pkg` is computed as `!q.w.x.has_pkg(ps)`. If both a class `a.Outer` (with nested types) and a subpackage `a.Outer` exist in the workspace index, `not_pkg` is `false` and `a.Outer`'s nested types are never searched.

---

## False Alarms Checked and Cleared

1. **`PSIG_ERASED_OK` fast path (`engine/sem/java_ty.blood:839-862`, `engine/sem/java_over.blood:709-719,1660-1670`, `engine/sem/java_decl.blood:287-297`):** Sound. `ty_needs_sub` recursively rejects any `TY_VAR` or `W_SUPER`; `JPool.list` (`engine/sem/java_ty.blood:594-617`) canonically interns lists with full equality comparison; `W_EXTENDS` erases to its outer class correctly (e.g., `List<? extends Foo>` erases to `List`).
2. **`java_access_rank` (`engine/sem/java_decl.blood:18-24`):** Sound. Interface methods without `S_PRIVATE` rank as `public` (3); Java 9+ `private` interface methods rank as 0.
3. **`java_goes(st, rt)` direction (`engine/sem/java_decl.blood:1036,1185`):** Sound. `Q.java_goes(to, from)` (`engine/sem/java_ex.blood:425`) takes the target type first, so `java_goes(st, rt)` properly checks covariant return assignability (`rt <: st`).
4. **Constructor method references to `protected` constructors (`engine/sem/java_check.blood:728`):** Sound. Requiring `same_pkg` matches JLS §6.6.2.2 (constructor method references cannot access cross-package `protected` constructors even inside subclasses).
5. **`from == r.file` in `java_prot_ok` (`engine/sem/java_over.blood:1509`):** Sound. A Java compilation unit has a single package declaration, so same file guarantees same package.
6. **`private` unqualified access check (`engine/sem/java_decl.blood:2622-2626`):** Sound. `jd_encloses(me_ref, decl_r)` permits inner/sibling classes enclosed by `decl_r` while rejecting an outer class trying to access an inner class's `private` member unqualified.
7. **`private` qualified instance access (`engine/sem/java_decl.blood:2617-2621`):** Sound. `private` members are not inherited by subclasses (JLS §8.2), so `sub.priv` is illegal even inside `Outer` (`recv_ty.r != decl_r`).
8. **`weaker-access` guard `!q.java_abstract(cm.r)` (`engine/sem/java_decl.blood:1170`):** Sound. An abstract non-public superclass method does not cause a `weaker-access` error against an interface method in an abstract subclass, whereas a concrete non-public superclass method does.
9. **`private` method overriding/hiding non-private supertype method (`engine/sem/java_decl.blood:880-905`):** Real compile error per JLS §8.4.8.2/§8.4.8.3 (including `private` vs non-static interface method and `private static` vs `public static` superclass method). Only the diagnostic code for `private` instance vs `public static` superclass method differs (`weaker-access` instead of `override-static`).
10. **`nearest_local` forward-reference loop (`engine/sem/scope.blood:54-72`):** Sound for Java because `engine/syn/java.blood:340,1065,1248` set `Local.from = name.end`, so a later local declaration in the same block is not in scope at an earlier statement.
11. **`L_TPARAM` shadowing in `Q.name` (`engine/sem/scope.blood:511-514`):** Sound. When a method type parameter shares a name with an enclosing class's member type in `want == NONE`, `java_name_in` returns `DEF_BUILTIN` `TY_VAR`, so the guard keeps the local type parameter; when shadowed by an enclosing field, it returns the field (JLS §6.4.2).
12. **Saving `weak` instead of returning in `java_name_in` (`engine/sem/java.blood:1761`):** Sound for `private` or cross-package package-private superclass fields. They are not inherited (JLS §8.2), so they do not shadow an enclosing class's accessible field (JLS §6.4.1).
13. **`spare` guard for same-namespace fields (`engine/sem/java.blood:1207`):** Sound when both `sp.best` and `p.best` are fields in a single inheritance chain: per JLS §8.2–§8.3, `Base`'s `private` (or package-private) field hides `Grand`'s accessible field inside `Base`, so `Grand`'s field is not inherited by `Sub`. Only cross-namespace blocking (Bug 16) is wrong.
14. **Same-file top-level types before imports (`engine/sem/java.blood:1800-1806`):** Sound per JLS §6.4.1.
15. **Same-package types before `java.lang.*` and on-demand imports (`engine/sem/java.blood:1846-1848`):** Sound per JLS §6.4.1.
16. **Static-import overload merging in `java_fun` (`engine/sem/java_over.blood:2469-2479`):** Sound for collecting unrelated `static_exact` overloads and merging related classes (JLS §7.5.3 / §15.12.2).
17. **`java_seen_as` (`engine/sem/java_over.blood:1338-1344`):** Sound; verifies arity, absence of unknowns, and canonical `JPool` id equality.
18. **Same-class hiding in `java_member_in` (`engine/sem/java.blood:1193`):** Sound; immediately returns `first` when `rank > 0`, correctly hiding inherited fields/types declared on `t.r` itself.
19. **Anonymous class `protected` constructor invocation (`engine/sem/java.blood:4927`):** Sound per JLS §6.6.2.2 (`is_anon` allows cross-package `new Base() {}`).
