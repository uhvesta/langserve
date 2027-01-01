# Audit of `engine/sem/java_throw.blood` (JLS §11.2 / §14.20)

Static audit of `engine/sem/java_throw.blood` (and the helpers it calls in `java.blood`, `java_ex.blood`, `java_over.blood`, and `java_check.blood`) against JLS §11.2 (Exception Checking) and §14.20 (`try` statements). Based strictly on the JLS specification and codebase analysis; no external compiler was run.

---

## Summary Table

| ID | Location | Class | Area | Summary |
|----|----------|-------|------|---------|
| B1 | `engine/sem/java_throw.blood:425, 433` | Wrong-reject + Wrong-accept | §11.2.2 / §11.2.3 | Type variable thrown in `try` vs concrete subtype `catch` causes false `never-thrown` and drops `t` from rethrow `again` |
| B2 | `engine/sem/java_throw.blood:397` | Wrong-accept | §14.20.3.1 | Try-with-resources skips `close()` lookup for `TY_VAR` resources (`<T extends AutoCloseable>`) and emits `who: true` |
| B3 | `engine/sem/java_throw.blood:398-402` (`java_over.blood:1614-1624`) | Wrong-reject | §14.20.3.1 / §9.4.1.3 | Resource inheriting conflicting `close()` `throws` clauses ignores `q.shared` and drops `h.more`, keeping one arbitrary superinterface |
| B4 | `engine/sem/java_throw.blood:168-216` (vs `:254`) | Wrong-accept | §11.2.2 / §15.12.2 | `ex_of_call` ignores explicit type arguments (`Foo.<IOException>run(() -> {})`) when a throwing-lambda/mref arg is present |
| B5 | `engine/sem/java_throw.blood:216` | Wrong-accept | §18.4 / §11.2.2 | `from_arg` skips lower/equality bounds from sibling non-lambda args and drops upper bound `<E extends IOException>` when lambda throws nothing |
| B6 | `engine/sem/java_throw.blood:227, 235` | Wrong-accept | §11.2.2 / §18.1.3 | Recursive generic call passing own in-scope `throws E` parameter drops `E` (missing `&& !q.java_inside(h.r)`) |
| B7 | `engine/sem/java_throw.blood:226-234` (`java.blood:3021, 3029, 3239, 3249`) | Wrong-accept | §18.4 / §11.2.2 | Unbound `<E extends IOException>` is silently dropped when `java_binds_in` leaves `E` unbound (non-bare statements, intersection bounds) |
| B8 | `engine/sem/java_throw.blood:278-288` | Wrong-accept | §15.9 / §11.2.2 | `J_NEW` calls `ex_of` instead of `ex_of_call` (and never calls `ex_lax`), so generic constructor `throws E` is never inferred |
| B9 | `engine/sem/java_throw.blood:173-175` | Wrong-accept | §15.12.2.4 / §18.1.3 | Varargs generic `throws E` parameter (`Throwing<E>...`) is not recognized by `from_arg`, dropping lambda exceptions |
| B10 | `engine/sem/java_throw.blood:203-208` (vs `:305-308`, `java.blood:1628`) | Wrong-reject | §10.7 / §15.13.3 | Missing `skip_clone` for `arr::clone` method reference inside generic call arg falsely reports `CloneNotSupportedException` |
| B11 | `engine/sem/java_throw.blood:92, 133` | Wrong-accept | §15.13.3 | `ex_ctor_mref` skips varargs SAMs (`pmax == 255`) and drops varargs constructors when `all_known == false` |
| B12 | `engine/sem/java_throw.blood:502` | Wrong-accept | §8.9.1 / §11.2.3 | `ex_class` discards `made` returned for `J_ECONST` anonymous bodies (enum constant instance fields and initializers) |
| B13 | `engine/sem/java_throw.blood:499-503` | Wrong-accept | §8.9.2 / §11.2.3 | `ex_class` never checks the implicit enum constructor's declared checked exceptions for enum constants |
| B14 | `engine/sem/java_throw.blood:192, 205, 211` | Wrong-reject | §11.2.3 | `ex_of_call` silently drops `UNSURE` lambda/mref throws and ambiguous/unresolved mref throws instead of pushing `who: true` |

---

## Real Bugs

### B1 — Type variable thrown in `try` vs concrete subtype `catch`
- **Location:** `engine/sem/java_throw.blood:425` and `:433`
- **JLS rule:** §11.2.3 (reachable `catch` for checked exception subtype of the thrown exception's bound), §11.2.2 (precise rethrow)
- **Cause:** When `inner` holds a `TY_VAR` `e.ty` (e.g. `E extends Exception`) and a `catch` clause names a concrete subtype `t` (e.g. `IOException`), both directions of `ex_under` return `MISFIT`:
  - `ex_under(E, IOException)` -> `java_goes(IOException, E)` -> checks `java_bounds(E)` (`[Exception]`) -> `java_goes(IOException, Exception)` -> `MISFIT`.
  - `ex_under(IOException, E)` -> `java_goes(E, IOException)` -> `java_ex.blood:526-530` sees `to.k == TY_VAR` with `java_inside(E.r)` -> `MISFIT`.
  Line 425 therefore leaves `some == false`, and line 433 skips pushing `t` to `again`. When `throw e;` later runs at lines 324-334, it emits nothing and returns early without falling through to `jc_ty`.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  class Repro {
      <E extends Exception> void m(E ex) throws E {
          try {
              throw ex;
          } catch (IOException e) {
              throw e; // IOException is not declared by `throws E`
          }
      }
  }
  ```
- **Expected:** `catch (IOException e)` is reachable (no `never-thrown`); `throw e;` reports `unreported exception IOException` (not assignable to `E`).
- **Actual:** False `never-thrown` on `catch (IOException e)`, and `throw e;` is silently accepted (wrong-accept).
- **Minimal fix:** When `e.ty.k == TY_VAR` and `t.k == TY_INST`, also check whether `t` is assignable to any upper bound `b` of `e.ty` (`q.java_bounds(e.ty)`): if `q.ex_under(t, b) != MISFIT`, set `some = true` at line 425 and push `t.clone()` to `again` at line 433 (only when `e.ty` is not assignable to an earlier catch clause).

---

### B2 — Try-with-resources drops `close()` exceptions for type-variable resources
- **Location:** `engine/sem/java_throw.blood:397`
- **JLS rule:** §14.20.3.1 (implicit `close()` invocation on resource variable throws according to the resource's static type)
- **Cause:** Line 397 checks `if t.k != TY_INST { inner.push(JEx { t: k, who: true }); continue }`. When a resource has type `T` (`TY_VAR`, e.g. `<T extends AutoCloseable>` or `<T extends Closeable>`), `close()` is never looked up. Pushing `who: true` both suppresses `unreported-exception` and suppresses `never-thrown` on unrelated `catch` clauses.
- **Minimal Java repro:**
  ```java
  import java.io.Closeable;
  import java.sql.SQLException;
  class Repro {
      <T extends Closeable> void bad(T r) {
          try (T x = r) {} // missing throws IOException
      }
      <T extends Closeable> void badCatch(T r) throws java.io.IOException {
          try (T x = r) {}
          catch (SQLException e) {} // never thrown
      }
  }
  ```
- **Expected:** `bad` reports `unreported exception IOException`; `badCatch` reports `never-thrown` for `SQLException`.
- **Actual:** Both are silently accepted (wrong-accept).
- **Minimal fix:** When `t.k == TY_VAR`, inspect `q.java_bounds(t)` and resolve `JX_CLOSE` on each bound that is a subtype of `AutoCloseable` (combining their throws, falling back to `who: true` only if a bound is not `TY_INST` or `close()` cannot be resolved).

---

### B3 — Try-with-resources with conflicting inherited `close()` `throws` clauses
- **Location:** `engine/sem/java_throw.blood:398-402` (interacting with `engine/sem/java_over.blood:1614-1624`)
- **JLS rule:** §14.20.3.1, §9.4.1.3 (an abstract method inherited from multiple superinterfaces with identical signatures and compatible return types has an effective `throws` clause equal to the intersection of the inherited `throws` clauses)
- **Cause:** In `java_over.blood:1614-1624`, when two abstract `close()` methods with identical parameter lists and return type `void` are merged, `q.shared` is incremented and `out[i]` is overwritten with the last candidate (`c`), discarding the other candidate's `throws` clause. Unlike `ex_find:42` and `java_check.blood:1668`, `ex_try:398-402` never resets or checks `q.shared` and omits `others` when constructing `JHit`.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  import java.sql.SQLException;
  interface CloseIO extends AutoCloseable { @Override void close() throws IOException; }
  interface CloseSQL extends AutoCloseable { @Override void close() throws SQLException; }
  interface CloseBoth extends CloseIO, CloseSQL {}
  class Repro {
      void f(CloseBoth r) {
          try (r) {} // effective close() throws neither IOException nor SQLException
      }
  }
  ```
- **Expected:** Accepted with no `throws` clause (neither `IOException` nor `SQLException` can be thrown by any implementation of `CloseBoth`).
- **Actual:** Wrongly rejected with `unreported exception` for whichever superinterface's `close()` remained in `out[i]`.
- **Minimal fix:** Reset `q.shared = 0` before `q.java_method(t, JX_CLOSE, ...)` and propagate `others` and `q.shared > 0` into `JHit.ok` (to stop false rejects immediately); ideally compute the `throws` intersection across all maximally-specific inherited abstract `close()` declarations.

---

### B4 — Explicit type arguments ignored in `ex_of_call` with throwing lambda/mref
- **Location:** `engine/sem/java_throw.blood:168-216` (compare `ex_lax` at `:254`)
- **JLS rule:** §15.12.2, §11.2.2 (explicit type arguments fix `E` unconditionally)
- **Cause:** `ex_lax:254` correctly returns early for explicit type arguments (`a.<R, E>f(..)`), so the lambda is checked against the explicit `E`. However, `ex_of_call` lacks that guard: it walks the arguments, sets `from_arg = true` at lines 187/195, collects only what the lambda body throws, and hits `if from_arg { continue }` at line 216—never consulting the explicit type arguments returned by `java_binds`.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  class Repro {
      interface Throwing<E extends Exception> { void run() throws E; }
      static <E extends Exception> void run(Throwing<E> r) throws E { r.run(); }
      void test() {
          Repro.<IOException>run(() -> {}); // explicitly declares E = IOException
      }
  }
  ```
- **Expected:** `unreported exception IOException` on `Repro.<IOException>run(...)`.
- **Actual:** `lam_ex` is empty and `from_arg` skips `binds`, so the call is silently accepted (wrong-accept). (Similarly, `Repro.<Exception>run(() -> { throw new IOException(); })` propagates `IOException` instead of `Exception`.)
- **Minimal fix:** Guard the `from_arg` branch with the same explicit-type-argument check used in `ex_lax:254` (`!(n.f & JF_RECV != 0 && is_punct(cx.toks[n.t.to_u64() - 1], GT))`), falling through to `java_subst(u0, h.r, binds)` when explicit type arguments are present.

---

### B5 — `from_arg` drops sibling lower bounds and upper bound `<E extends IOException>`
- **Location:** `engine/sem/java_throw.blood:216`
- **JLS rule:** §18.4, §18.5.2, §11.2.2
- **Cause:** Setting `from_arg = true` whenever any lambda/mref argument corresponds to a SAM throwing `u0` causes line 216 to skip all other constraints on `u0`:
  1. Sibling non-lambda arguments that impose a wider lower/equality bound (e.g. `Class<E>` given `Exception.class`).
  2. The type parameter's own upper bound when the lambda throws no checked exceptions and `RuntimeException` is not a subtype of that upper bound (e.g. `<E extends IOException>`).
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  class Repro {
      interface Throwing<E extends Exception> { void run() throws E; }
      static <E extends IOException> void runIO(Throwing<E> r) throws E { r.run(); }
      static <E extends Exception> void runBoth(Class<E> c, Throwing<E> r) throws E { r.run(); }

      void a() {
          runIO(() -> {}); // E resolves to IOException (RuntimeException </: IOException)
      }
      void b() throws IOException {
          runBoth(Exception.class, () -> { throw new IOException(); }); // E = Exception
      }
  }
  ```
- **Expected:** `a()` reports `unreported exception IOException`; `b()` reports `unreported exception Exception`.
- **Actual:** Both are silently accepted (wrong-accept).
- **Minimal fix:** When `from_arg` is `true`, still check: (a) if any non-lambda argument constrains a lower/equality bound (`has_lower`), also emit `sub = java_plain(java_subst(u0, h.r, binds))` when known; (b) if `lam_ex` is empty (no checked exceptions from the lambda/mref), check `u0`'s upper bound against `RuntimeException` and emit the upper bound if `RuntimeException` is not a subtype of it.

---

### B6 — Recursive generic call passing own in-scope `throws E` parameter drops `E`
- **Location:** `engine/sem/java_throw.blood:227` and `:235`
- **JLS rule:** §11.2.2, §18.1.3
- **Cause:** Inside a generic method `<E extends Exception> void m(E e)`, a recursive call `m(e)` binds `E` to `h.r`'s own in-scope type variable `E`. Unlike `ex_of:80` (which checks `u.r == h.r && !q.java_inside(h.r)`), lines 227 and 235 check `!(sub.k == TY_VAR && sub.r == h.r)` without checking `!q.java_inside(h.r)`. Line 235 therefore skips pushing `E` even though `E` is fixed and in scope.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  class Repro {
      <E extends Exception> void bad(E e) {
          bad(e); // missing `throws E`
      }
      <E extends Exception> void catchable(E e) throws E {
          try {
              catchable(e);
          } catch (IOException x) {} // reachable since E extends Exception
      }
  }
  ```
- **Expected:** `bad` reports `unreported exception E`; `catchable` accepts `catch (IOException x)` (once B1 is also fixed).
- **Actual:** `bad` is silently accepted (wrong-accept); `catchable` emits false `never-thrown`.
- **Minimal fix:** Change both guards at lines 227 and 235 from `!(sub.k == TY_VAR && sub.r == h.r)` to `!(sub.k == TY_VAR && sub.r == h.r && !q.java_inside(h.r))` (matching `ex_of:80`).

---

### B7 — Unbound `<E extends IOException>` silently dropped in `ex_of_call`
- **Location:** `engine/sem/java_throw.blood:226-234` (interacting with `engine/sem/java.blood:3021, 3029, 3239, 3249`)
- **JLS rule:** §18.4 (resolution of an unconstrained type variable in a `throws` clause picks `RuntimeException` if it is a subtype of all upper bounds, otherwise the upper bound)
- **Cause:** `java_binds_in` fills an unbound `E extends IOException` to its upper bound only for `only_untyped_lam`, bare statement / comparison contexts (`java.blood:3021`), or `java_want` when target type is unknown/`Object` (`java.blood:3239`), and only when `bs.len() == 1` (`java.blood:3029, 3249`). For calls like `int x = fail();`, `sink(fail());`, or `<E extends IOException & Serializable> void fail() throws E`, `binds` leaves `E` unbound, so `ex_of_call:232` hits `continue` and drops `IOException`.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  import java.io.Serializable;
  class Repro {
      static <E extends IOException> int fail() throws E { return 0; }
      static <E extends IOException & Serializable> void failInter() throws E {}
      static void sink(int x) {}

      void test1() { int x = fail(); }    // missing throws IOException
      void test2() { sink(fail()); }      // missing throws IOException
      void test3() { failInter(); }       // missing throws IOException
  }
  ```
- **Expected:** All three report `unreported exception IOException`.
- **Actual:** Silently accepted (wrong-accept) when `java_binds` leaves `E` unbound.
- **Minimal fix:** In the `else` branch at `ex_of_call:231-233`, instead of `continue`, inspect `q.java_bounds(u0)`: if `RuntimeException` is not a subtype of every bound (e.g. `b` is `IOException`), push the checked bound (or `who: true` if uncertain).

---

### B8 — Generic constructors bypass `ex_of_call` and `ex_lax`
- **Location:** `engine/sem/java_throw.blood:278-288`
- **JLS rule:** §15.9.3, §11.2.2, §18.1.3
- **Cause:** The `J_NEW` arm of `ex_in` calls `q.ex_of(h, id, mut out)` (line 283) instead of `q.ex_of_call(...)`, and never calls `q.ex_lax(...)`. For any generic constructor declaring `throws E`, `ex_of:80` marks `E` as `open = true` and pushes `who: true`.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  import java.sql.SQLException;
  class Repro {
      interface Throwing<E extends Exception> { void run() throws E; }
      <E extends Exception> Repro(E e) throws E {}
      <E extends Exception> Repro(Throwing<E> r) throws E { r.run(); }

      void a() { new Repro(new IOException()); }                       // missing throws IOException
      void b() { new Repro(() -> { throw new IOException(); }); }      // missing throws IOException
      void c() { new <IOException>Repro((Throwing<IOException>) () -> {}); } // missing throws IOException
      void d() throws IOException {
          try { new Repro(new IOException()); }
          catch (SQLException e) {}                                    // never thrown
      }
  }
  ```
- **Expected:** `a`/`b`/`c` report `unreported exception IOException`; `d` reports `never-thrown` for `SQLException`.
- **Actual:** All four are silently accepted (wrong-accept).
- **Minimal fix:** Handle generic constructors in `J_NEW` with `ex_lax` (offset for receiver/type kid `1` or `2` instead of `JF_RECV`) and `ex_of_call` (passing the argument slice start index and explicit constructor type argument check `<...>` before the class type).

---

### B9 — Varargs generic `throws E` parameter drops lambda/mref exceptions
- **Location:** `engine/sem/java_throw.blood:173-175`
- **JLS rule:** §15.12.2.4, §18.1.3, §11.2.2
- **Cause:** For a varargs method `void runAll(Throwing<E>... rs) throws E`, `ps` has length `1` and `ps[0]` is an array type `Throwing<E>[]`. `ex_of_call:174-175` calls `q.java_sam(pk)` directly on the array type (returns `.None`), and `ai - from >= ps.len()` skips all arguments after index `0`. `from_arg` stays `false`, `has_lower` becomes `true` (because `ex_param_constrains_lower` recurses into `t.args[0]`), and if `binds` cannot infer `E` from the lambda bodies, lines 235-238 push nothing.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  class Repro {
      interface Throwing<E extends Exception> { void run() throws E; }
      @SafeVarargs
      static <E extends Exception> void runAll(Throwing<E>... rs) throws E {
          for (Throwing<E> r : rs) r.run();
      }
      void test() {
          runAll(() -> { throw new IOException(); }); // missing throws IOException
      }
  }
  ```
- **Expected:** `unreported exception IOException`.
- **Actual:** Silently accepted (wrong-accept).
- **Minimal fix:** When `y.pmax == 255` and `pi >= ps.len() - 1` and `ps[ps.len() - 1].is_b("array")`, unwrap the varargs element type `ps[ps.len() - 1].arg(0)` before calling `java_sam` (in both `ex_of_call` and `ex_lax`).

---

### B10 — Missing `skip_clone` for `arr::clone` method reference in generic call arg
- **Location:** `engine/sem/java_throw.blood:203-208` (compare `:305-308` and `engine/sem/java.blood:1628`)
- **JLS rule:** §10.7 (`clone()` on an array type declares no checked exceptions), §15.13.3
- **Cause:** `java.blood:1628` returns the built-in non-throwing `clone()` only when `want == 0`. For a method reference `a::clone`, `want` is `NONE`, so `java_ref` resolves to `Object.clone()` (which declares `throws CloneNotSupportedException`). `ex_in:305-308` works around this with `skip_clone`, but `ex_of_call:203-208` does not.
- **Minimal Java repro:**
  ```java
  class Repro {
      interface Throwing<E extends Exception> { Object apply() throws E; }
      static <E extends Exception> Object run(Throwing<E> t) throws E { return t.apply(); }
      void test(int[] a) {
          run(a::clone); // legal: array clone() throws no checked exceptions
      }
  }
  ```
- **Expected:** Accepted with no `throws` clause.
- **Actual:** Wrongly rejected with `unreported exception CloneNotSupportedException`.
- **Minimal fix:** Factor the `skip_clone` check from `ex_in:305-308` into a shared helper and call it in `ex_of_call:203-208` as well.

---

### B11 — `ex_ctor_mref` skips varargs SAMs and drops varargs constructors when `all_known == false`
- **Location:** `engine/sem/java_throw.blood:92` and `:133`
- **JLS rule:** §15.13.3 (exceptions of a constructor reference)
- **Cause:**
  1. Line 92 returns immediately if the target functional interface's single abstract method is varargs (`if sam_y.pmax == 255 { return }`).
  2. Lines 107-110 only increment `count` for fixed-arity constructors (`cy.pmin == sam_n && cy.pmax == sam_n`). If `all_known` is `false` (line 123, e.g. SAM parameter mentions an out-of-scope type variable) and the only matching constructor is varargs (`count == 0`), line 133 (`if count > 1`) pushes nothing.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  class Repro {
      interface VarFactory { Repro make(String... args); }
      Repro(String... args) throws IOException {}
      void test() {
          VarFactory f = Repro::new; // incompatible thrown exception IOException
      }
  }
  ```
- **Expected:** `unreported exception IOException` on `Repro::new`.
- **Actual:** Silently accepted (wrong-accept).
- **Minimal fix:** Remove the early return at line 92 (or resolve against varargs constructors with matching fixed prefix) and, when `all_known == false` and `count == 0`, check if any candidate in `ctors` is varargs with `pmin <= sam_n` (pushing its throws if unique, or `who: true` if multiple).

---

### B12 — `ex_class` discards `made` for enum constant anonymous bodies
- **Location:** `engine/sem/java_throw.blood:502`
- **JLS rule:** §8.9.1, §11.2.3 (instance initializers and instance field initializers in an enum constant body cannot throw checked exceptions)
- **Cause:** Line 502 calls `let _ = q.ex_class(cx, mut c, c.tree.kid(k, k.n.to_u64() - 1), true)`. Because the anonymous body node has `n.k != J_CLASS` (it is a body node), `ex_class:539` skips calling `ex_report(cx, mut c, made, allowed)` and instead returns `made` at line 611—which line 502 discards with `let _`.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  enum E {
      A {
          int x = boom();     // unreported exception IOException
          { boom(); }         // unreported exception IOException
      };
      static int boom() throws IOException { throw new IOException(); }
  }
  ```
- **Expected:** Both `boom()` calls report `unreported exception IOException`.
- **Actual:** Silently accepted (wrong-accept).
- **Minimal fix:** Append the returned `made` vector from line 502 into `fixed` (just like `J_NEW` appends `made` into `out` at lines 285-286), so line 508 reports it against `[]`.

---

### B13 — `ex_class` never checks implicit enum constructor `throws`
- **Location:** `engine/sem/java_throw.blood:499-503` (and not checked in `engine/sem/java_decl.blood`)
- **JLS rule:** §8.9.2, §11.2.3 (an enum constant implicitly invokes a constructor of the enum class; checked exceptions declared by that constructor cannot be caught or declared)
- **Cause:** For `J_ECONST`, line 501 only calls `ex_kids` on the argument expressions `0..k.n - body`. It never resolves the enum constructor invoked by the enum constant or checks its `throws` clause.
- **Minimal Java repro:**
  ```java
  import java.io.IOException;
  enum E {
      A;
      E() throws IOException {}
  }
  ```
- **Expected:** `unreported exception IOException` (enum constant `A` implicitly calls `E()`).
- **Actual:** Silently accepted (wrong-accept).
- **Minimal fix:** In `ex_class` when handling `J_ECONST`, resolve the matching enum constructor for the constant's argument list and report any checked exceptions it declares against `[]` (or report on the constructor header in `java_decl.blood`).

---

### B14 — `ex_of_call` drops `UNSURE` lambda/mref throws and unresolved/ambiguous mref throws
- **Location:** `engine/sem/java_throw.blood:192, 205, 211`
- **JLS rule:** §11.2.3 (conservative exception analysis when a type or overload is unknown)
- **Cause:**
  1. At lines 192 and 211, `else if q.ex_checked(le.ty) == FITS` silently drops exceptions where `ex_checked` returns `UNSURE` (e.g., exception whose superclass is missing) instead of pushing `who: true`.
  2. At line 205, when a method reference argument `ab` fails `k.def == DEF_SYM && !k.weak && !k.vague && k.more.len() == 0 && !q.doubt` (e.g., overloaded method reference), nothing is pushed to `mref_ex` (not even `who: true`), even though `from_arg` was set to `true` at line 195.
- **Expected:** When a thrown exception's checkedness is `UNSURE` or an mref target is unresolved/ambiguous, emit `JEx { t: id, who: true }` so enclosing `try` blocks suppress `never-thrown`.
- **Actual:** `who` remains `false`, allowing a spurious `never-thrown` diagnostic on an enclosing `catch`.
- **Minimal fix:** Push `JEx { t: id, who: true }` when `q.ex_checked(...) == UNSURE` at lines 192 and 211, and in the `else` branch of line 205.

---

## Minor / Quality Findings

1. **Duplicate / exponential traversal of throwing-lambda bodies** (`engine/sem/java_throw.blood:277` + `:189`; `engine/sem/java_check.blood:132-138`): `ex_in` on `J_CALL` runs `ex_kids` (visiting the `J_LAMBDA` body) and then `ex_of_call:189` calls `ex_in` on the same lambda body again. Because `JCheck.say` does not deduplicate diagnostics, any diagnostic inside the lambda body is emitted twice (and $2^d$ times for $d$ nested generic throwing calls).
2. **Invalid non-`Throwable` catch types may also emit `never-thrown`** (`engine/sem/java_throw.blood:423`): `ex_checked` does not verify `java_is_sub(t.r, Throwable.r)`, so invalid code like `try {} catch (String s) {}` gets `never-thrown` in addition to `not-throwable`.
3. **`ex_of_call` with multiple throwing lambdas** (`engine/sem/java_throw.blood:186-216`): For `run(() -> { throw new IOException(); }, () -> { throw new SQLException(); })`, `ex_of_call` propagates `{IOException, SQLException}` rather than their LUB `Exception`, so an outer `catch (ReflectiveOperationException e)` can get a false `never-thrown`.
4. **Anonymous class capturing an outer catch parameter** (`engine/sem/java_throw.blood:491`): `ex_class` saves and clears `c.agains` to prevent local/anonymous class methods from confusing shadowed parameters with the enclosing `catch` parameter, which is right for methods—but an anonymous class's instance initializer that captures and rethrows an effectively-final outer `catch (Exception e)` falls back to the declared type `Exception` instead of the precise rethrown set.

---

## False Alarms Checked

The following areas were audited and verified **not** to be bugs in `java_throw.blood`:

- **Basic §11.2.2 precise rethrow:**
  - `try { throw new IOException(); } catch (Exception e) { throw e; }` collects `IOException` into `again` (`:433`) and rethrows only `IOException` (`:330`).
  - Empty `try {} catch (Exception e) { throw e; }` produces `again = []`, `who = false`, and is accepted with no `throws` clause.
  - `try { throw new Exception(); } catch (IOException e) { throw e; }` pushes `IOException` (not `Exception`) via the `else if q.ex_under(t, e.ty) == FITS` branch at `:433`.
  - Non-effectively-final catch parameter (`e = new Exception(); throw e;` or `e = null; throw e;`): `writes` (`:347-379`) detects `J_ASSIGN` (including inside `if`/`switch`/nested `try` and parenthesized `(e) = ...` via `c.bare`), and `:441-443` falls back to the declared catch type(s).
  - `try` with an unknown throw (`who == true`) sets `JAgain.who = true` (`:439`), suppressing false positives on rethrow.
  - `writes` returns `false` on `J_CLASS` (`:350`), so field writes in local/anonymous classes do not spoil effective finality.
- **Multi-catch disjointness and rethrow union:**
  - Disjointness (`catch (IOException | FileNotFoundException e)`, `catch (FileNotFoundException | IOException e)`, duplicates) is checked in `engine/sem/java_check.blood:2594-2597` (`bad-catch`).
  - Multi-catch rethrow union works because `before` (`:414`) is captured before iterating the alternatives, so sibling alternatives do not hide each other (`:431`) and all contribute to `again` (`:433`).
  - `never-thrown` is checked independently per alternative (`:423-426`).
  - Reassignment of a multi-catch parameter (invalid Java) sets `who: lost || h.n > 2` (`:443`).
- **Unreachable `catch` rules (§11.2.3):**
  - `catch (Exception e)` and `catch (Throwable e)` are exempted by `!q.java_is_sub(rt.r, t.r)` (`:423`).
  - `catch (RuntimeException e)` and `catch (Error e)` are exempted by `q.ex_checked(t) == FITS` (`:423`).
  - Catching a subtype of a checked exception thrown in `try` (e.g. `catch (FileNotFoundException)` for `IOException`) is permitted by `q.ex_under(t, e.ty) != MISFIT` (`:425`).
  - Unknown throws (`who == true`) suppress `never-thrown` (`:423`).
  - `already-caught` and `never-thrown` are mutually exclusive via `else if` (`:422-423`).
- **Try-with-resources (non-bug cases):**
  - `var r = ...` and `final var r = ...` are handled because `JP.local` (`engine/syn/java_tree.blood:838-843`) advances past `final` and annotations before parsing `var`, so `w.a` points directly at `JV_VAR`.
  - Effectively-final pre-declared resource variables (`try (r) {}`) use `q.jc_ty(cx, c, k)` (`:396`).
  - `null` initializer (`try (AutoCloseable r = null) {}`) still checks `AutoCloseable.close()`.
  - Overriding `close()` with no `throws` clause clears the checked exception cleanly.
- **Generic `throws` subtype checking:**
  - `<E extends IOException, F extends IOException> void f(E e) throws F { throw e; }` is correctly rejected: in `java_ex.blood:514-525`, `from.k == TY_VAR` runs before `to.k == TY_VAR` (`:526`), checks `java_goes(F, IOException)`, and returns `MISFIT`.
  - `<E extends F, F extends IOException> void f(E e) throws F { throw e; }` is correctly accepted via `java_goes(F, F) == FITS`.
- **Lambdas / method references (non-bug cases):**
  - Receiver expression of a method reference (`makeResource()::toString`) is traversed into enclosing `out` at `:296` per §15.13.3.
  - Direct `arr::clone` method references are exempted from `CloneNotSupportedException` at `:305-308`.
  - `ex_against:481, 484` conservatively returns when the target SAM is unresolved or open.
  - `ex_lax` prevents false reports inside lambdas whose SAM declares the generic method's `E`.
- **Constructors and initializers (non-bug cases):**
  - Static initializers and static fields are reported against `[]` (`:498, :508`).
  - Interface and `@interface` fields (both use `JV_INTERFACE`, `engine/syn/java_tree.blood:997`) are reported against `[]` (`:494, :498, :508`).
  - Instance fields and instance initializers of a class are reported against the intersection of all constructors not delegating via `this(...)` (`:511-539`), with `this(...)` constructors skipped and checked via `ex_method`.
  - Anonymous class instance initializers propagate out to the enclosing method via `made` (`:285-286`).
  - Implicit `super()` is checked for both default-constructor classes (`:584-587`) and explicit constructors lacking `this(...)`/`super(...)` (`:589-601`), substituting generic superclass type arguments (`:578`).
  - `finally` blocks that cannot complete normally swallow `try`/`catch` exceptions via `c.stuck` (`:459`, set at `engine/sem/java_flow.blood:850`).
  - `ex_in` does not prune `if (false)` branches, matching JLS §14.21 conditional-compilation reachability.
- **`assert`, `yield`, `switch`:**
  - `ex_in`'s default arm (`:341`) and `writes` (`:363`) traverse all children of `J_ASSERT` (condition + optional message), `J_YIELD` (value), `J_SWITCH` (selector + cases), and `J_CASE` (constants, patterns, `when` guards, arrow expressions, and colon statement lists). `assert` throws only unchecked `AssertionError`.
- **`ex_checked` on intersection bounds (`:16-24`):**
  - Per JLS §4.4, a class bound must appear first in a type variable's intersection bound, so inspecting `b[0]` is sound for valid Java `throws` type parameters.
- **`throw null;` (`:338`):**
  - Correctly emits no checked exception (`NullPointerException` is unchecked).
- **`throw cond ? new IOException() : new SQLException();` (`:338`):**
  - Correctly uses the expression's static type (`Exception`) per JLS §11.2.2.
