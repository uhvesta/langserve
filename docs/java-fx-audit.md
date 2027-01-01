# `engine/sem/java_fx.blood` Audit

Audit of `engine/sem/java_fx.blood` (base commit `6bcdb06d`), covering Java failure analysis (checked/unchecked throws, `try`/`catch`/`finally`, precise rethrow, `try-with-resources`, wrapped causes, guard intrinsics, generic SAM forwarding, and `CompletableFuture` chains).

No existing files were modified. This module is currently invoked by `engine/sem/java_fx_tests.blood` (`java_declared_throws`, `java_method_failures`, `java_call_failures`); it is separate from `engine/sem/java_throw.blood` (compile-time exception checking) and `Q.java_fx` in `engine/sem/effects.blood`.

## High-Severity Bugs

### 1. `jfx_always_exits` reads `n.t` instead of `n.x` on `J_BREAK`
- **Location:** `engine/sem/java_fx.blood:1112-1114` (AST layout: `engine/syn/java_tree.blood:62-63, 782-789`).
- **JLS rule:** JLS 14.15, 14.20.2. A `break L;` targeting a label `L` declared inside a `finally` block completes `L` normally; it does not complete the `finally` block abruptly, so pending exceptions from `try`/`catch` still propagate.
- **Repro:**
  ```java
  class MyEx extends Exception {}
  class A {
      void f() throws MyEx {
          try {
              throw new MyEx();
          } finally {
              L: { break L; }
          }
      }
  }
  ```
- **Expected vs actual:** Expected `MyEx` uncaught (`JFX_EXACT`). Actual: `n.t` is the `break` keyword token (`JK_BREAK`), never the label token (`n.x`), so `labels.contains(...)` is always `false`, `jfx_always_exits` returns `true`, and `jfx_try` marks `MyEx` as `handled = true` (`JFX_CANNOT_FAIL`).
- **Minimal fix:** Check `n.x` instead of `n.t` on line 1113:
  ```blood
  if n.x != NONE && labels.contains(toks[n.x.to_u64()].h) { false } else { true }
  ```

### 2. `jfx_throw` falsely rethrows declared `catch` types on empty precise-rethrow set
- **Location:** `engine/sem/java_fx.blood:1222-1226, 1261-1275`.
- **JLS rule:** JLS 11.2.2. A `throw e` of a final or effectively final catch parameter `e` only throws exception types that the `try` block can throw, are not caught by an earlier `catch` clause, and are assignable to `e`'s declared type(s).
- **Repro:**
  ```java
  class BaseEx extends Exception {}
  class SubEx extends BaseEx {}
  class A {
      void f() {
          try { int x = 1; } catch (Exception e) { throw e; }
      }
      void g() {
          try { throw new SubEx(); } catch (SubEx e) {} catch (BaseEx e) { throw e; }
      }
  }
  ```
- **Expected vs actual:** Expected no checked exception thrown from `f()` or `g()` (`JFX_CANNOT_FAIL`). Actual: `ag.fails.len() == 0 && ag.unknown == 0` triggers lines 1261-1275, falsely emitting checked `Exception` (for `f`) and `BaseEx` (for `g`) with `origin: "rethrow"`.
- **Minimal fix:** Add `reassigned: bool` to `JFxAgain` (`false` at line 1223, `true` at line 1225), and gate line 1261 on `ag.reassigned && ag.fails.len() == 0 && ag.unknown == 0`.

### 3. `jfx_is_cf_call` matches unrelated types via `contains("CompletableFuture")` / `"CompletionStage"` and ignores package
- **Location:** `engine/sem/java_fx.blood:639, 649, 657, 665` (caller: `jfx_check_cf`, lines 886-954).
- **JLS / API rule:** Only `java.util.concurrent.CompletableFuture` and `CompletionStage` methods participate in future failure propagation. Furthermore, `CompletionStage` itself does not declare `get()` or `join()`.
- **Repro:**
  ```java
  import java.util.List;
  import java.util.concurrent.CompletableFuture;
  class A {
      CompletableFuture<String> f(List<CompletableFuture<String>> list) {
          return list.get(0);
      }
  }
  ```
- **Expected vs actual:** Expected `List.get(0)` not to throw `InterruptedException` or `ExecutionException`. Actual: `list`'s declaration text `"List<CompletableFuture<String>>"` matches `ts.contains("CompletableFuture")` at line 657, so `jfx_check_cf` treats `list.get(0)` as `CompletableFuture.get()` and falsely reports checked `InterruptedException` and `ExecutionException`. The same false match applies to `Map<K, CompletableFuture<V>>.get`, `Optional<CompletableFuture<T>>.get`, and `ThreadLocal<CompletableFuture<T>>.get`, as well as custom classes named `CompletableFuture` or `CompletionStage` outside `java.util.concurrent`.
- **Minimal fix:** Remove the `ts.contains(...)` fallback at line 657, check `pkg_h == hash(b"java.util.concurrent")` for simple-name checks, and return `false` immediately when `h.def == DEF_SYM` resolves to a known non-`CompletionStage` declaring type.

### 4. `jfx_check_guard` hijacks unrelated `Objects` and `Preconditions` classes
- **Location:** `engine/sem/java_fx.blood:688-699` (called from `jfx_call_node:1074`).
- **JLS rule:** JLS 15.12. Method resolution binds to the declaring class and package; a non-JDK `Objects` or non-Guava `Preconditions` class has its own `throws` clause and body.
- **Repro:**
  ```java
  package com.acme;
  import java.io.IOException;
  class Objects {
      static void requireNonNull(Object x) throws IOException { throw new IOException(); }
  }
  class Preconditions {
      static void checkArgument(boolean ok) throws IOException { throw new IOException(); }
  }
  class A {
      void f(Object x) throws IOException { Objects.requireNonNull(x); }
      void g(boolean ok) throws IOException { Preconditions.checkArgument(ok); }
  }
  ```
- **Expected vs actual:** Expected checked `IOException` for both `f` and `g`. Actual: for `com.acme.Objects`, line 688 leaves `kind = 0`, then line 696 matches bare receiver text `"Objects"` and sets `kind = 1`, replacing `IOException` with unchecked `NullPointerException`. For `com.acme.Preconditions`, line 689 matches `!external`, replacing `IOException` with unchecked `IllegalArgumentException`.
- **Minimal fix:** Guard the syntactic fallback at line 692 with `h.def != DEF_SYM`, and remove `|| !q.w.x.files[h.r.file.to_u64()].external` (and require Guava's package when `h.def == DEF_SYM`) on line 689.

### 5. `jfx_sam_forward` drops callee body, skips non-lambda `Throwing<E>` args, ignores callee catches, and misses varargs
- **Location:** `engine/sem/java_fx.blood:982-1015, 1053-1054` (caller: `jfx_call_node:1088`).
- **JLS rule:** JLS 11.2, 15.12. Invoking `<E extends Exception> void f(Throwing<E> fn) throws E` can throw exceptions from `f`'s own body and from every `Throwing<E>` argument, and `f` may catch specific exceptions thrown by `fn`.
- **Repros:**
  ```java
  import java.io.IOException;
  interface Throwing<E extends Exception> { void run() throws E; }
  class A {
      static <E extends Exception> void withGuard(Throwing<E> fn) throws E {
          if (fn == null) throw new IllegalStateException();
          fn.run();
      }
      static <E extends Exception> void runBoth(Throwing<E> a, Throwing<E> b) throws E {
          a.run();
          b.run();
      }
      static <E extends Exception> void ignoreIO(Throwing<E> fn) throws E {
          try { fn.run(); } catch (IOException e) {}
      }
      static <E extends Exception> void runAll(Throwing<E>... actions) throws E {
          for (Throwing<E> a : actions) a.run();
      }
      void c1() { withGuard(() -> {}); }                          // misses IllegalStateException
      void c2(Throwing<IOException> u) throws IOException {
          runBoth(() -> {}, u);                                   // misses u's IOException
      }
      void c3() throws IOException {
          ignoreIO(() -> { throw new IOException(); });           // falsely reports IOException
      }
      void c4() throws IOException {
          runAll(() -> {}, () -> { throw new IOException(); });   // misses varargs lambda IOException
      }
  }
  ```
- **Expected vs actual:**
  - `c1`: expected `IllegalStateException`; actual `JFX_CANNOT_FAIL` because `jfx_call_node:1088` returns immediately without calling `jfx_callee`.
  - `c2`: expected `IOException` (or `unknown_calls > 0`); actual `JFX_CANNOT_FAIL` because arg 0 sets `from_arg = true` and arg 1 (`J_NAME`) is skipped.
  - `c3`: expected `IOException` not uncaught; actual `IOException` is merged directly from the lambda without checking `ignoreIO`'s `try/catch`.
  - `c4`: expected `IOException`; actual `ps[0]` is array `Throwing<E>[]` so `java_sam` returns `.None` and arg 1 fails `pi < ps.len()`.
- **Minimal fix:** Track uninspected non-lambda arguments matching `throws_u0` individually (adding `unknown_calls` instead of relying on a single `from_arg` boolean); also inspect `h.r`'s body for non-SAM exceptions (or avoid returning early before `jfx_callee` when the body can throw/catch); unwrap the element type of a trailing varargs parameter.

### 6. `jfx_in_node` skips `J_MREF` target expressions
- **Location:** `engine/sem/java_fx.blood:1377` (and `jfx_inspect_fn_arg:771-781`).
- **JLS rule:** JLS 15.13.3. For a method reference of the form `ExpressionName :: ...` or `Primary :: ...`, the target reference expression is evaluated immediately when the method reference expression is evaluated (only the referenced method call itself is deferred).
- **Repro:**
  ```java
  class Service { void run() {} }
  class A {
      Service getService() { throw new IllegalStateException("sync"); }
      void f() { Runnable r = getService()::run; }
  }
  ```
- **Expected vs actual:** Expected `IllegalStateException` uncaught (`JFX_EXACT`). Actual: `J_MREF => {}` drops `getService()`, reporting `JFX_CANNOT_FAIL`. The same omission occurs when `getService()::run` is passed to `CompletableFuture.runAsync(...)` or a SAM-forwarding call (`jfx_inspect_fn_arg` never evaluates the receiver expression).
- **Minimal fix:** For `J_MREF`, evaluate `kid(n, 0)` synchronously into the caller's `out` whenever it is a value expression (not a type node/type name).

### 7. `jfx_throw` omits constructor calls and anonymous class initializers on `throw new Ex(...)`
- **Location:** `engine/sem/java_fx.blood:1280-1330` (contrast `jfx_in_node:1378-1411`).
- **JLS rule:** JLS 14.18, 15.9.4. `throw new Ex(args) { ... }` executes `Ex`'s constructor and any anonymous class instance initializers before throwing the created object; if either completes abruptly with another exception, that exception is thrown instead.
- **Repro:**
  ```java
  class MyEx extends Exception {
      MyEx() { throw new IllegalStateException("ctor"); }
  }
  class A {
      void f() { throw new MyEx(); }
      void g() throws MyEx {
          throw new MyEx() { { throw new IllegalStateException("init"); } };
      }
  }
  ```
- **Expected vs actual:** Expected `IllegalStateException` reported for both `f` and `g`. Actual: only constructor arguments are walked; neither the constructor callee nor the anonymous class `J_INIT`/`J_FIELDS` blocks are analyzed, so `IllegalStateException` is dropped.
- **Minimal fix:** Reuse the `J_NEW` constructor invocation and anonymous-class instance initializer traversal from `jfx_in_node` inside `jfx_throw` after capturing `wrapped_cause`.

### 8. `jfx_callee` suppresses `unknown_calls` at `depth == 0` for concrete record methods and constructors
- **Location:** `engine/sem/java_fx.blood:513-516` (cross-ref `engine/syn/java.blood:978-981`).
- **JLS rule:** JLS 8.10. Only implicitly declared record component accessors and the default canonical constructor have trivial bodies; explicit record methods, overridden accessors, and explicit/compact constructors can throw arbitrary exceptions.
- **Repro:**
  ```java
  record R(int x) {
      void boom() { throw new IllegalStateException(); }
  }
  class A {
      void f(R r) { r.boom(); } // analyzed at depth = 0
  }
  ```
- **Expected vs actual:** Expected `JFX_MAYBE_MORE` (`unknown_calls == 1`) at `depth = 0` because `boom()`'s body is not scanned. Actual: `is_rec && y.flags & S_BODY != 0` is `true` for every concrete record method/constructor, suppressing `unknown_calls += 1` and reporting `JFX_CANNOT_FAIL`.
- **Minimal fix:** Restrict the exemption to synthesized component accessors (not explicit methods, constructors, or overridden accessors).

## Medium-Severity Bugs

### 9. `jfx_matches` heuristic fallback misclassifies `Exception`, `RuntimeException`, and same-name types
- **Location:** `engine/sem/java_fx.blood:260-269`.
- **JLS rule:** JLS 11.1.1, 14.20. `catch (Exception e)` catches `Exception` subclasses (including `class ParseError extends Exception`) and does not catch `Error` subclasses or direct `Throwable` subclasses. Distinct exception classes in different packages with the same simple name do not match.
- **Repro (when JDK is absent or one side is unresolved `Ty {}`):**
  - `class ParseError extends Exception {}` in `try { throw new ParseError(); } catch (Exception e) {}` -> falsely unmatched because `"ParseError".ends_with("Error")`.
  - `class FatalFault extends Error {}` in `try { throw new FatalFault(); } catch (Exception e) {}` -> falsely caught because `"FatalFault"` does not end with `"Error"`.
  - `p1.MyEx` vs `p2.MyEx` -> falsely matched by simple-name equality `en == cn`.
- **Minimal fix:** Restrict name-equality fallback to cases where types are genuinely unresolved (avoiding cross-package collisions) and avoid inferring `Error` inheritance from the suffix `"Error"`.

### 10. `jfx_is_checked` substring check misclassifies checked exceptions
- **Location:** `engine/sem/java_fx.blood:233-236`.
- **JLS rule:** JLS 11.1.1. Checked vs unchecked status depends on subtyping `RuntimeException` or `Error`, not substring presence in the written base type.
- **Repro (when JDK is absent or `java_line(t.r).sure` is `false`):** `class MyEx extends ErrorDetailBase {}` or `class MyEx extends RuntimeExceptionHelper {}` matches `raw.contains("Error")` / `raw.contains("RuntimeException")` and is falsely marked `checked = false`.
- **Minimal fix:** Compare resolved references or exact unqualified/qualified type names instead of substring `contains`.

### 11. `jfx_mark_async_handled` mutates source `CompletableFuture` state in-place
- **Location:** `engine/sem/java_fx.blood:586-603, 845-850`.
- **API rule:** `CompletableFuture.handle`, `exceptionally`, and `exceptionallyCompose` return a new `CompletableFuture`; they do not clear failures on the receiver future.
- **Repro:**
  ```java
  var f = CompletableFuture.supplyAsync(() -> { throw new IllegalStateException(); });
  var recovered = f.exceptionally(ex -> "ok");
  f.join(); // still fails with CompletionException wrapping IllegalStateException
  ```
- **Expected vs actual:** Expected `f.join()` to still surface `IllegalStateException`. Actual: `jfx_mark_async_handled` marks `f`'s entry `handled = true` in `out.fails` and calls `st.future_fails[i].1.clear()`, erasing the failure from `f.join()`.
- **Minimal fix:** Return handled/unhandled status for the derived call result instead of clearing the receiver variable's `future_fails` entry and mutating prior `out.fails` entries in-place.

### 12. `jfx_check_cf` skips functional-arg evaluation when `eval_args == true` and keeps `async_future = true` on inline `.get()`/`.join()`
- **Location:** `engine/sem/java_fx.blood:802-816, 851-862, 867-885, 923-941`.
- **Repros:**
  ```java
  // (a) Synchronous failure while building the argument is dropped:
  CompletableFuture.supplyAsync(makeSupplier()); // makeSupplier() throws IllegalStateException
  // (b) Inline chain .get() / .join() leaves ISE tagged async_future = true:
  CompletableFuture.supplyAsync(() -> { throw new IllegalStateException(); }).get();
  ```
- **Expected vs actual:**
  - (a) `makeSupplier()`'s synchronous `IllegalStateException` should be recorded; instead `fn_idx` is omitted from the `eval_args` loop and `jfx_inspect_fn_arg` only increments `unknown_calls`.
  - (b) Receiver `rn` is `J_CALL` (not `J_NAME`), so line 871/927 skips clearing `async_future`, and `eval_args` merges `ISE` directly into `out` with `async_future = true`.
- **Minimal fix:** When `eval_args` is `true` and the `fn_idx` argument is neither `J_LAMBDA` nor `J_MREF`, evaluate it via `jfx_in` into `out` (in addition to incrementing `unknown_calls`). For `.get()`/`.join()`, evaluate non-`J_NAME` receivers into a temporary `JavaFailures` and clear `async_future` before merging into `out`.

### 13. `jfx_callee` skips substitution when `!f.declared` and leaks raw `TY_VAR` on `depth >= 1`
- **Location:** `engine/sem/java_fx.blood:495, 528-537`.
- **JLS rule:** JLS 8.4.6, 15.12. Class type parameters instantiate to the receiver's type arguments; uninstantiated method or raw-receiver type parameters are open to the caller.
- **Repro:**
  ```java
  class Box<E extends RuntimeException> {
      void h() throws E {}
      void run() { h(); }
  }
  class A {
      void f(Box<IllegalStateException> b) { b.run(); } // depth = 2
  }
  ```
- **Expected vs actual:** Expected `IllegalStateException` for `f`. Actual: `run()` stores `E` with `declared = false`, so line 528 skips `java_subst` and leaks raw `E`. When `call_args.len() == 0` (raw receiver) or `f.ty` is a method type parameter, line 528 also skips the `open` check from line 495 (`depth == 0`) and leaks raw `E` instead of incrementing `unknown_calls`.
- **Minimal fix:** Run `java_subst` regardless of `f.declared` when `f.ty.known() && call_args.len() > 0`, and increment `out.unknown_calls` if the resulting `TY_VAR` satisfies `!q.java_inside(ty.r)`.

### 14. `jfx_method_scan` omits instance field initializers and instance initializer blocks for constructors
- **Location:** `engine/sem/java_fx.blood:437-444` (contrast `jfx_in_node:1384-1393`).
- **JLS rule:** JLS 12.5. Instance variable initializers and instance initializers execute during constructor invocation (unless the constructor delegates via `this(...)`).
- **Repro:**
  ```java
  class A {
      int x = fail();
      int fail() { throw new IllegalStateException(); }
      A() {}
  }
  ```
- **Expected vs actual:** Expected `IllegalStateException` for `A()`. Actual: `JFX_CANNOT_FAIL` because only the constructor block is scanned.
- **Minimal fix:** For non-delegating `K_CTOR` symbols, also scan the enclosing class's non-static `J_INIT` and `J_FIELDS` nodes.

### 15. `jfx_try` skips `close()` resolution for `TY_VAR` try-with-resources types
- **Location:** `engine/sem/java_fx.blood:1166-1169`.
- **JLS rule:** JLS 14.20.3. A resource may have a type variable type bounded by `AutoCloseable`.
- **Repro:**
  ```java
  class CloseEx extends Exception {}
  class MyRes implements AutoCloseable { public void close() throws CloseEx {} }
  class A {
      <R extends MyRes> void f(R r) throws CloseEx { try (r) {} }
  }
  ```
- **Expected vs actual:** Expected `CloseEx` (`origin: "close()"`). Actual: `t.k != TY_INST` short-circuits to `inner.unknown_calls += 1`.
- **Minimal fix:** When `t.k == TY_VAR`, check `q.java_bounds(t)` for a bound implementing `AutoCloseable` and resolve `close()` on it.

### 16. Stale `q.at_file` / `q.at_sym` across recursive `jfx_method` / `jfx_callee` calls
- **Location:** `engine/sem/java_fx.blood:446-466, 758, 1016-1035, 1076-1089, 1346`.
- **Root cause:** Top-level entry points save/restore `q.at_file` and `q.at_sym`, but `jfx_method`, `jfx_callee`, and `jfx_call_node`'s `eval_args` loop do not. Evaluating a cross-file argument call in `jfx_call_node` (lines 1076-1080) leaves `q.at_file`/`q.at_sym` pointing at the other file/method when `jfx_sam_forward` calls `q.java_inside` (lines 1018, 1035) and `q.java_binds` (line 1016). Similarly, `jfx_inspect_fn_arg:758` (`q.java_open`) and `jfx_throw:1346` (`q.java_inside`) can observe stale context.
- **Minimal fix:** Save/restore `q.at_file` and `q.at_sym` around `jfx_method` and `eval_args`, and set them to `(r.file, r.sym)` on entry to `jfx_method_scan`.

### 17. Cross-file `take_doc` re-entry drops second method in an already-borrowed file
- **Location:** `engine/sem/java_fx.blood:449-457, 519-523`.
- **Root cause:** If `A.a` calls `B.b` which calls a different method `A.a2`, `jfx_method(A.a)` already took `A.java` out of `q.docs`. Inside `B.b`, `cur_d` is `B.java`, so line 519 takes the `else` branch and calls `jfx_method(A.a2)` -> `q.take_doc(A.java)` returns `.None` -> `unknown_calls += 1`.
- **Minimal fix:** Keep active `(file, Doc, JCheck)` tuples in a stack inside `JFxState` and look up `to.file` there before calling `q.take_doc`.

## Minor / Lower-Severity Issues

### 18. `jfx_writes` scans into nested class/method bodies
- **Location:** `engine/sem/java_fx.blood:1092-1105`.
- **Issue:** In `catch (BaseEx e) { class L { void m(BaseEx e) { e = null; } } throw e; }`, `e = null` inside `L.m` lies within the catch block's token range, so `jfx_writes` falsely treats the outer catch parameter `e` as reassigned and disables precise rethrow.
- **Minimal fix:** Skip nested `J_CLASS`, `J_LAMBDA`, and `J_MREF` subtrees when scanning downward in `jfx_writes`.

### 19. `jfx_add` silently truncates at 64 failures and deduplicates distinct same-named classes
- **Location:** `engine/sem/java_fx.blood:148-155` (`Index.name` returns simple name: `engine/idx/index.blood:242`).
- **Issue:** Failures beyond index 63 are dropped without incrementing `unknown_calls`, so `finalize()` can still report `JFX_EXACT`. Distinct `p1.MyEx` and `p2.MyEx` collapse into one entry because deduplication checks `o.name == f.name` rather than `o.ty.r == f.ty.r`.
- **Minimal fix:** Increment `fs.unknown_calls` on overflow, and compare `o.ty.r == f.ty.r` when both are `TY_INST`.

### 20. `J_LOCAL` / `J_ASSIGN` lose `future_fails` on aliasing and clear unconditionally inside branches
- **Location:** `engine/sem/java_fx.blood:1413-1441`.
- **Issue:** `var f2 = f1;` does not copy `f1`'s `future_fails` to `f2`, and `if (cond) { f = safeFuture; }` unconditionally clears `f`'s `future_fails`.
- **Minimal fix:** Copy `jfx_get_future` when the initializer/RHS is a `J_NAME`, and avoid clearing `future_fails` for assignments nested inside conditional branches.

### 21. `java_call_failures` inconsistency on anonymous `J_NEW` and non-callable `K_CLASS`
- **Location:** `engine/sem/java_fx.blood:350, 354-367` (contrast `jfx_in_node:1384-1409`).
- **Issue:** `java_call_failures` skips anonymous class `J_INIT`/`J_FIELDS` blocks and increments `unknown_calls` for `!is_callable(y.kind)`, whereas `jfx_in_node` scans anonymous initializers and ignores `!is_callable(y.kind)`. Also, an unrelated syntax error anywhere in the file (`c.tree.bad.len() != 0`) disables guard, `CompletableFuture`, and SAM-forwarding analysis.

### 22. Minor API coverage gaps
- `jfx_is_cf_handle` (lines 622-626) omits `exceptionallyComposeAsync`.
- `jfx_is_cf_chain` (lines 613-620) omits `thenAcceptBoth`, `thenAcceptBothAsync`, `runAfterBoth`, `runAfterBothAsync`, `runAfterEither`, `runAfterEitherAsync`.
- `jfx_sam_forward` (line 987) ignores `_ssure` (unresolved `throws` on the SAM method).
- `jfx_try` (line 1178) defines unused `exc_ty`, and line 1198 does not recognize `catch (Throwable t)` as `catches_all` when the JDK is absent (`thr_ty.k != TY_INST`).
- `jfx_is_known_unchecked` (lines 177-204) omits several standard unchecked exceptions (e.g. `IllegalMonitorStateException`, `ArrayStoreException`, `NegativeArraySizeException`, `CancellationException`, `RejectedExecutionException`, `EmptyStackException`, `DateTimeException`) in the no-JDK fallback.

## False Alarms Checked (Ruled Out)

- **`J_LABEL.t` in `jfx_always_exits:1126`:** Verified `engine/syn/java_tree.blood:804` calls `p.finish(J_LABEL, a, m)`, setting `n.t` to the label token. Only `J_BREAK` (line 1113) uses the wrong field (`n.t` instead of `n.x`).
- **`J_CONTINUE => true` in `jfx_always_exits:1111`:** Valid per JLS 14.20.2 — an abrupt `continue` exiting a `finally` block discards pending exceptions from `try`/`catch`.
- **Catch parameter shadowed by a local variable `e` in `jfx_throw:1246-1279`:** Disallowed by JLS 6.4.1 (cannot redeclare a local with the same name as an enclosing catch parameter in the same method); `this.e` parses as `J_FIELD`, not `J_NAME`. Nested `catch` clauses search `st.agains` from the back.
- **`lp == n.t + 1` in `jfx_sam_forward:963-964` with explicit type arguments (`A.<IOException>withGuard(...)`):** Verified `engine/syn/java_tree.blood:623-628` skips `<...>` before assigning `n.t`, so `n.t + 1` is still `(`.
- **`array.clone()` returning no exceptions (`jfx_call_node:1062-1068`):** Correct per JLS 10.7.
- **`whenComplete` / `whenCompleteAsync` in `jfx_is_cf_chain` rather than `jfx_is_cf_handle` (line 618):** Correct — `whenComplete` propagates upstream failures.
- **Catch body writing to `out` rather than `inner` (`jfx_try:1227`):** Correct — prevents subsequent `catch` clauses from catching exceptions thrown by earlier `catch` clauses.
- **`finally` base range vs `jfx_add` deduplication (`jfx_try:1149, 1235`):** `jfx_add` compares `o.handled == f.handled`, so an uncaught failure from before `try` stays below `base`, and an identical failure after a swallowing `try/finally` is added anew.
- **`final var r = new MyRes()` in `jfx_try:1161`:** Verified `JP.local` (`engine/syn/java_tree.blood:838-843`) skips `final` before building `J_TYPE`, so `w.a` points to `var`.
- **`TY_VAR` intersection bound loop in `jfx_is_checked:207-220`:** A Java type variable can extend at most one class bound alongside interfaces; if that class is unchecked, `res` becomes `false` and breaks.
- **Reverse index loop in `jfx_writes:1094-1103`:** Verified `JP.done` (`engine/syn/java_tree.blood:213-222`) appends nodes in post-order (children before parent), so walking down until `n.a < a` stays within the subtree.
- **Skipping `J_LAMBDA` bodies on creation (`jfx_in_node:1377`):** Correct — creating a lambda does not execute its body.
- **`Executor` / secondary future args in `jfx_check_cf` (`lines 812, 835, 859`):** `supplyAsync(fn, executor)`, `thenApplyAsync(fn, executor)`, and `thenCombineAsync(other, fn, executor)` evaluate `other` and `executor` when `eval_args` is `true`.

## Out-of-Scope Design Choices

- Implicit JVM runtime traps (dereference `NullPointerException`, division by zero `ArithmeticException`, cast `ClassCastException`, array bounds `ArrayIndexOutOfBoundsException`, `assert` `AssertionError` under `-ea`) are not modeled.
