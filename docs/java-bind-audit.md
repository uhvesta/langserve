# Java Pattern Binding & Flow Scoping Audit

Scope: JLS 21 (Chapters 6, 8, 14, 15, 16) audit of Java binding, pattern variable scoping, `switch`/`if`/`while`/`for`/`try` flow scoping, `can_complete_normally`, blank-final/shadowed locals, and `instanceof` binding visibility against the codebase at base commit `6bcdb06d`.

> **File layout note:** `java_bind.blood` lives at `engine/syn/java_bind.blood` (not `engine/sem/java_bind.blood`), and there is no `java_pat.blood` in the repository. This audit covers `engine/syn/java_bind.blood` (297 lines) and its semantic counterparts `engine/sem/java_flow.blood` (1006 lines) and `engine/sem/java_cover.blood` (289 lines), plus the relevant consumer sites in `engine/sem/scope.blood` and `engine/sem/java_check.blood`.

## Summary

| # | Severity | File & Line(s) | JLS 21 Rule | Summary |
|---|----------|----------------|-------------|---------|
| 1 | High | `engine/syn/java_bind.blood:194`, `engine/sem/java_flow.blood:655-664` | §6.3.2, §14.7 | `J_LABEL` propagates pattern variables out of labeled statements |
| 2 | Medium | `engine/syn/java_bind.blood:202-206` | §14.22, §15.29 | `JBind.always` only recognizes literal `true` / `(true)` |
| 3 | Medium | `engine/syn/java_bind.blood:221, 291-297` | §14.20.2, §14.22 | `JBind.again` mishandles labeled `continue`, unreachable `continue`, and `try-finally` |
| 4 | Medium | `engine/syn/java_bind.blood:269-288` | §14.20.2, §14.22 | `JBind.leaves` ignores `finally` blocks that cannot complete normally |
| 5 | Medium | `engine/syn/java_bind.blood:174, 181, 192` | §6.3.2.3–§6.3.2.5 | Loops pass `far = true, []` to `breaks`, suppressing pattern vars on outer-labeled `break` |
| 6 | High | `engine/sem/java_flow.blood:170-197, 205-226, 617-629, 637-653` | §6.3.2, §16, §15.27.2 | Dead `FV_BIND` entries remain in `f.names` after `if`/`while`/`do` (and `f.next` leaks); breaks field DA/DU and triggers false `not-effectively-final` |
| 7 | High | `engine/sem/java_flow.blood:439, 472, 597, 765` | §6.4, §6.4.1, §14.11.1 | `pv.nest == f.nests.len()` treats `FN_GUARD` and `FN_LAMBDA` as shadowing scopes, missing `already-defined` collisions |
| 8 | High | `engine/sem/java_flow.blood:358, 796, 807` | §6.3.1.6 | `f.ends` retains stale `binds` bits `>= next` across `fl_switch`'s `f.close`, hiding `undefined` errors on reused slots |
| 9 | Medium | `engine/sem/java_flow.blood:182-190, 876-885` | §6.3.2, §6.4.1 | `fl_inner` / `fl_class` never update `c.class`, so `fl_read` checks the enclosing class for shadowing fields |

---

## Real Bugs

### 1. `J_LABEL` propagates pattern variables out of labeled statements

- **Location:** `engine/syn/java_bind.blood:194`; `engine/sem/java_flow.blood:655-664`
- **JLS rule:** JLS 21 §6.3.2 (and §6.3.2.1–§6.3.2.6) and §14.7. Labeled statements `L: S` are not among the statement forms that introduce pattern variables; a pattern variable introduced by `S` is never in scope after `L: S`. Moreover, when `S` contains `break L;`, the labeled statement completes normally per JLS 21 §14.7 / §14.22, so using the pattern variable afterward is unsound.
- **Minimal Java repro:**
  ```java
  class C {
      String s = "field";

      void withBreak(Object o) {
          L: if (!(o instanceof String s)) {
              break L;
          }
          System.out.println(s.length()); // NOT pattern var `s` (JLS 6.3.2); resolves to field `C.s`
      }

      void withoutBreak(Object o) {
          L: if (!(o instanceof String s)) {
              return;
          }
          System.out.println(s.length()); // ERROR expected: `s` is not in scope after `L:` (resolves to field `C.s` if present)
      }
  }
  ```
- **Expected vs actual:**
  - `withBreak`: `s` is out of scope after `L:`. `java_flow.blood:663` (`f.take(k, FX_BREAK)`) drops `s` from `f.s.binds`, so flow checking rejects `s` when no field exists; however `java_bind.blood:194` returns `b.st(b.tree.kid(n, 0))` unconditionally, so `scope.blood` still resolves `s` to the pattern variable (disagreeing with `java_flow` and masking `C.s`).
  - `withoutBreak`: `s` is still out of scope after `L:` per JLS 21 §6.3.2. Both `java_bind.blood:194` and `java_flow.blood:655-664` leave `s` in scope.
- **Minimal fix proposal:**
  - In `engine/syn/java_bind.blood:194`, return `[]` after walking the labeled child:
    ```blood
    J_LABEL => { if n.n > 0 { let _ = b.st(b.tree.kid(n, 0)) }; [] }
    ```
  - In `engine/sem/java_flow.blood:655-664`, save `(names, next)` before `q.fl_s(cx, mut c, mut f, k)` and call `f.close(names, next)` after `f.take(k, FX_BREAK)`. (A local variable declaration cannot directly be the body of a labeled statement per JLS 21 §14.4, so only pattern variables introduced by `k` are closed.)

---

### 2. `JBind.always` only recognizes literal `true` and `(true)`

- **Location:** `engine/syn/java_bind.blood:202-206` (called at lines `217`, `221`, `226`)
- **JLS rule:** JLS 21 §14.22 (Unreachable Statements) and §15.29 (Constant Expressions). For `while (e)`, `do S while (e)`, and `for (...; e; ...)`, any constant expression `e` of type `boolean` with value `true` (e.g., `!false`, `true && true`, `1 == 1`, `(boolean) true`, or a constant variable `final boolean T = true`) prevents the loop from exiting via the condition evaluating to `false`.
- **Minimal Java repro:**
  ```java
  class C {
      String s = "field";

      void m(Object o) {
          if (!(o instanceof String s)) {
              while (!false) {
                  return;
              }
          }
          System.out.println(s.length()); // JLS 6.3.2.2 + 14.22: MUST resolve to pattern var `s`
      }
  }
  ```
- **Expected vs actual:**
  - Expected: `while (!false)` cannot complete normally, so the `if` branch cannot complete normally and `s` is visible after the `if`.
  - Actual: `JBind.always` returns `false` for `!false`, so `goes_on` returns `true` for the loop and the `if`, omitting the visibility span after the `if`. `scope.blood` then fails to bind `s` to the pattern variable (or wrongly resolves it to field `C.s`).
- **Minimal fix proposal:** Extend `JBind.always` with a small syntactic boolean constant folder covering `J_LIT`, `J_PAREN`, `J_UN` (`!`), `J_BIN` (`&&`, `||`, `==`, `!=`), and `J_CAST` (`boolean`). For constant expressions that depend on `final` constant variables (e.g. `final boolean T = true`), `java_bind` runs during parsing (`engine/syn/java.blood:127`) without type/constant context; full JLS §15.29 fidelity requires feeding `java_const.blood` results into pattern scope computation (or computing pattern visibility spans during/after `java_flow`).

---

### 3. `JBind.again` mishandles labeled `continue`, unreachable `continue`, and `try-finally`

- **Location:** `engine/syn/java_bind.blood:221, 291-297`
- **JLS rule:** JLS 21 §14.22 and §14.20.2. A `do S while (e)` statement can complete normally because of a `continue` only if `S` contains a **reachable** `continue` targeting **this `do` statement** (unlabeled, or labeled with a label attached to this `do` statement), and not discarded by an enclosing `finally` block that cannot complete normally.
- **Minimal Java repro:**
  ```java
  class C {
      String s = "field";

      void labeledOuter(Object o, boolean c) {
          outer: while (c) {
              if (!(o instanceof String s)) {
                  do {
                      continue outer;
                  } while (c);
              }
              System.out.println(s.length()); // JLS 6.3.2.2 + 14.22: MUST resolve to pattern var `s`
          }
      }

      void swallowedByFinally(Object o, boolean c) {
          if (!(o instanceof String s)) {
              do {
                  try {
                      continue;
                  } finally {
                      return;
                  }
              } while (c);
          }
          System.out.println(s.length()); // JLS 6.3.2.2 + 14.22: MUST resolve to pattern var `s`
      }
  }
  ```
- **Expected vs actual:**
  - Expected: In both methods, the `do` loop cannot complete normally, so `s` is visible after the `if`.
  - Actual:
    1. Line 293 returns `true` for every `J_CONTINUE`, including labeled `continue outer;` targeting an enclosing loop.
    2. Line 295 loops through all children of a `J_BLOCK` without stopping when `!b.goes_on(kid)` (unlike `leaves` at line 285).
    3. Line 295 descends into `try`/`catch` children of `J_TRY` even when `n.f & JF_BODY != 0 && !b.goes_on(finally_kid)`.
- **Minimal fix proposal:** Pass `labels: Vec<u32>` (the labels directly attached to the `do` statement) into `again`, returning `true` for a labeled `continue` only when its label hash is in `labels`. Break out of the child loop in `J_BLOCK` when `!b.goes_on(kid)`, and for `J_TRY` with a non-normally-completing `finally`, inspect only the `finally` block.

---

### 4. `JBind.leaves` ignores `finally` blocks that cannot complete normally

- **Location:** `engine/syn/java_bind.blood:269-288` (used at lines `174`, `181`, `192`, `215`, `217`, `221`, `226`, `256`)
- **JLS rule:** JLS 21 §14.20.2 and §14.22. If the `finally` block of a `try` statement cannot complete normally, any abrupt completion (including `break` and `break L`) originating in the `try` or `catch` blocks is discarded and cannot exit the `try` statement.
- **Minimal Java repro:**
  ```java
  class C {
      String s = "field";

      void inIf(Object o) {
          if (!(o instanceof String s)) {
              while (true) {
                  try {
                      break;
                  } finally {
                      return;
                  }
              }
          }
          System.out.println(s.length()); // JLS 6.3.2.2 + 14.22: MUST resolve to pattern var `s`
      }

      void inWhile(Object o) {
          while (!(o instanceof String s)) {
              try {
                  break;
              } finally {
                  return;
              }
          }
          System.out.println(s.length()); // JLS 6.3.2.3 + 14.22: MUST resolve to pattern var `s`
      }
  }
  ```
- **Expected vs actual:**
  - Expected: `try { break; } finally { return; }` cannot complete via `break`, so both `while` loops cannot complete via `break`, and `s` is visible after the `if` / `while`.
  - Actual: `leaves` visits the `try` child, sees `J_BREAK`, and returns `true` without checking whether the `finally` child can complete normally. This breaks `goes_on` for `while`, `do`, `for`, `label`, and `switch`, and suppresses pattern variables in `J_WHILE`/`J_DO`/`J_FOR` at lines `174`, `181`, `192`.
- **Minimal fix proposal:** In `JBind.leaves`, when `n.k == J_TRY && n.f & JF_BODY != 0`, check `let fin = b.tree.kid(n, n.n.to_u64() - 1)`: if `!b.goes_on(fin)`, return `b.leaves(fin, far, more, inner)` instead of scanning resources/`try`/`catch`.

---

### 5. `J_WHILE`/`J_DO`/`J_FOR` pass `far = true, []` to `breaks`, suppressing pattern variables on outer-labeled `break`

- **Location:** `engine/syn/java_bind.blood:174, 181, 192`
- **JLS rule:** JLS 21 §6.3.2.3 (`while`), §6.3.2.4 (`do`), §6.3.2.5 (basic `for`). A pattern variable introduced by the loop condition when false is introduced by the loop statement if and only if the body does not contain a `break` statement **for which that loop statement is the break target**. A labeled `break L;` targeting an enclosing label `L:` does not break out of the loop to the statement immediately following the loop.
- **Minimal Java repro:**
  ```java
  class C {
      String s = "field";

      void m(Object o, boolean c) {
          L: {
              while (!(o instanceof String s)) {
                  if (c) break L;
              }
              System.out.println(s.length()); // JLS 6.3.2.3: MUST resolve to pattern var `s`
          }
      }
  }
  ```
- **Expected vs actual:**
  - Expected: `break L;` exits `L:`, not the `while` loop, so `s` is definitely matched and in scope right after the `while` loop. (`java_flow.blood` handles this correctly via `f.take(id, FX_BREAK)`.)
  - Actual: `java_bind.blood:174` calls `b.breaks(body, true, [])`, which treats any outer-labeled `break` as exiting the loop, so `s` is omitted from `b.spans` and `scope.blood` disagrees with `java_flow.blood`. (The same applies to `J_DO` at line 181 and `J_FOR` at line 192.)
- **Minimal fix proposal:** Pass the list of labels directly attached to the current statement (accumulated across nested `L1: L2: while (...)`) into `JBind.st` and pass `far = false, labels` to `b.breaks(body, false, labels)` while keeping `J_LABEL`'s return value `[]` (Bug 1).

---

### 6. Dead `FV_BIND` entries remain in `f.names` after `if`/`while`/`do` (and `f.next` leaks), breaking field DA/DU and triggering false `not-effectively-final` errors

- **Location:** `engine/sem/java_flow.blood:170-197, 205-226, 617-629, 637-653, 868, 975`
- **JLS rule:** JLS 21 §6.3.2 (pattern variable scope ends when leaving the branch/loop), §15.27.2 (effectively final capture), §16 (definite assignment/unassignment of blank `final` fields).
- **Root cause:** Unlike `J_FOR` (lines 640–653), `J_IF` (lines 617–628) and `J_WHILE | J_DO` (line 629) never remove dead `FV_BIND` entries from `f.names`. (Additionally, `f.next` is never reclaimed after `J_IF`/`J_WHILE`/`J_DO`, nor in `J_FOR` line 652 when `f.next != init_next`, leaking bitset slots toward `FL_MAX = 256`.) Because `f.find` returns the dead `FV_BIND` ahead of any outer `FV_FIELD`:
  1. In `fl_write` (lines 211, 216, 222), `v.ef = false` is mutated without checking `q.fl_means(cx, v, t)`, and the underlying `FV_FIELD` is never marked assigned (`f.set`).
  2. In `fl_read` (lines 170–196), when a dead `FV_BIND` is shadowed by a field (`q.java_name` succeeds), `fl_read` returns immediately without checking definite assignment on the underlying `FV_FIELD`.
- **Minimal Java repros:**
  ```java
  class FalseNotEffectivelyFinal {
      String s;

      void m(Object o) {
          if (o instanceof String s) {
              Runnable r = () -> System.out.println(s); // captures pattern var `s`
          }
          s = "field"; // assigns field `this.s`, NOT pattern var `s`
      }
  }

  class BlankFinalFieldShadowed {
      final String s;

      BlankFinalFieldShadowed(Object o) {
          if (o instanceof String s) {}
          System.out.println(s); // ERROR expected: blank final `s` not initialized (missed)
          s = "a";               // fails to mark field `s` assigned
          s = "b";               // ERROR expected: `s` might already have been assigned (missed)
      }
  }

  class ValidBlankFinalCtor {
      final String s;

      ValidBlankFinalCtor(Object o) {
          if (o instanceof String s) {}
          s = "a"; // valid initialization of `this.s`; line 975 falsely reports uninitialized
      }
  }
  ```
- **Expected vs actual:**
  - `FalseNotEffectivelyFinal`: valid Java; actual falsely reports `"local variables referenced from a lambda expression must be final or effectively final"`.
  - `BlankFinalFieldShadowed`: actual misses both `not-assigned` on read and `final-assignment` on the second write.
  - `ValidBlankFinalCtor`: valid Java; actual falsely reports `"variable s might not have been initialized"` at the end of the constructor (line 975).
- **Minimal fix proposal:**
  1. Add `f.prune_binds(from, next)` to drop `FV_BIND` entries in `f.names[from..]` whose `adr` is not in `f.s.binds`, and call `f.close(names, next)` whenever no entry in `from..` survives. Call it at the end of `J_IF`, `J_WHILE`, and `J_DO`, and fix `J_FOR` line 652 to also call `f.close(names, next)` when `f.names.len() == names`.
  2. Guard `ef = false` mutations and `f.set(i)` in `fl_write` with `q.fl_means(cx, v, t)`, and have `fl_read` delegate to checking the shadowed `FV_FIELD` (or skip dead `FV_BIND` entries in `f.find`).

---

### 7. `pv.nest == f.nests.len()` treats `FN_GUARD` and `FN_LAMBDA` as shadowing scopes

- **Location:** `engine/sem/java_flow.blood:439, 472, 597, 764-771`
- **JLS rule:** JLS 21 §6.4, §6.4.1, and §14.11.1. Only class/interface/enum/record declarations (`FN_CLASS`) introduce a boundary where a local/pattern variable may shadow an enclosing local variable, parameter, or pattern variable. Neither a `switch` `when` guard (`FN_GUARD`) nor a lambda expression (`FN_LAMBDA`) allows shadowing enclosing locals, and a `when` guard also shares its scope with both the case label's pattern variables and the switch rule/group body.
- **Minimal Java repro:**
  ```java
  class C {
      void m(Object o, Object y) {
          int x = 1;
          switch (o) {
              case String s when y instanceof Integer x -> {} // ERROR expected: `x` already defined
              default -> {}
          }
          switch (o) {
              case String s when y instanceof Integer s -> {} // ERROR expected: `s` already defined
              default -> {}
          }
          switch (o) {
              case String s when y instanceof Integer a -> {
                  int a = 2; // ERROR expected: `a` already defined
              }
              default -> {}
          }
          Runnable r = () -> {
              if (y instanceof Integer x) {} // ERROR expected: `x` already defined
          };
      }
  }
  ```
- **Expected vs actual:**
  - Expected: All four cases report `already-defined`.
  - Actual: `f.nests.push(FN_GUARD)` (line 765) and `f.nests.push(FN_LAMBDA)` (line 472) increment `f.nests.len()` from `0` to `1`. The collision checks `pv.nest == f.nests.len().to_u32()` at lines 439 (`fl_bind_pat`) and 597 (`J_LOCAL`) evaluate `0 == 1` (or `1 == 0` when returning from a guard to its switch body) and silently skip the error.
- **Minimal fix proposal:** Compute a class-nesting depth (e.g. `fn JFlow.class_depth(f: JFlow) -> u32` counting only `FN_CLASS` entries in `f.nests`) and store/compare that for variable-shadowing checks at lines 439 and 597, while keeping `f.nests` unchanged for effectively-final capture checks (`FN_LAMBDA`, `FN_CLASS`, `FN_GUARD`).

---

### 8. `f.ends` retains stale `binds` bits `>= next` across `fl_switch`'s `f.close`

- **Location:** `engine/sem/java_flow.blood:358, 796, 807`
- **JLS rule:** JLS 21 §6.3.1.6. A `switch` expression introduces pattern variables only within its own switch rule or switch labeled statement group; it introduces **no** pattern variables when true or false to an enclosing boolean expression.
- **Minimal Java repro:**
  ```java
  class C {
      void m(int x, Object o, Object y) {
          if (switch (x) {
              case 1 -> o instanceof String a; // allocates slot `k`, sets bit `k` in `f.ends.t.binds`
              default -> false;
          }) {
              if (y instanceof Integer b) {
                  // `b` reuses slot `k`, which is ALREADY set in `f.s.binds`!
              } else {
                  System.out.println(b); // ERROR expected: cannot find symbol `b` (MISSED!)
              }
          }
      }
  }
  ```
- **Expected vs actual:**
  - Expected: `b` is out of scope in the `else` branch and reports `undefined`.
  - Actual:
    1. `fl_switch` sets `f.ends = FC { t: yes, f: f.s }` at line 796 with bit `k` set in `yes.binds`.
    2. Line 807 calls `f.close(names, next)`, which truncates `f.names`, resets `f.next = k`, and masks `f.s` and `f.exits` — but does **not** mask `f.ends.t.binds` or `f.ends.f.binds`.
    3. `fl_cond` line 358 returns `FC { t: f.ends.t, f: f.ends.f }`, leaking stale bit `k` into the enclosing `if` then-branch.
    4. `y instanceof Integer b` allocates `adr = k`, snapshots `before = f.s` (with bit `k` already set), and passes `before` to the `else` branch, where `f.s.binds.has(k)` is `true` and `fl_read` skips the `undefined` error.
- **Minimal fix proposal:** In `fl_cond` at lines 357–358, restore the caller's `binds` bitset on the returned `FC` (matching what `J_CAST` does at lines 347–350):
  ```blood
  let binds = f.s.binds
  q.fl_x(cx, mut c, mut f, id)
  out = if n.k == J_SWITCH {
      FC { t: FS { ins: f.ends.t.ins, un: f.ends.t.un, binds, live: f.ends.t.live },
           f: FS { ins: f.ends.f.ins, un: f.ends.f.un, binds, live: f.ends.f.live } }
  } else { FC { t: f.s, f: f.s } }
  ```
  And in `JFlow.close` (lines 122–137), also mask `f.ends.t.binds` and `f.ends.f.binds` (plus `ins`/`un`) with `bits_to(next)`.

---

### 9. `fl_inner` / `fl_class` never update `c.class`, causing `fl_read` to check the wrong class for shadowing fields

- **Location:** `engine/sem/java_flow.blood:182-190, 876-885`
- **JLS rule:** JLS 21 §6.3.2, §6.4.1. When a dead pattern variable name refers to a field of a local or anonymous class, lookup must search that inner class (not the enclosing class).
- **Minimal Java repro:**
  ```java
  class C {
      void m(Object o) {
          class Inner {
              String s = "inner";
              void f(Object x) {
                  if (x instanceof String s) {}
                  System.out.println(s); // resolves to Inner.s; fl_read checks C instead of Inner -> FALSE `undefined`
              }
          }
      }
  }
  ```
- **Expected vs actual:**
  - Expected: `s` resolves to `Inner.s` with no error.
  - Actual: `fl_class` stores the inner class symbol in local `me` (line 885) without updating `c.class`, so `fl_read` line 186 queries `q.java_name(cx.file, c.class, v.h, ...)` on `C` instead of `Inner`. When `C` has no field `s`, `shadowed` stays `false` and `fl_read` emits a false `undefined` error.
- **Minimal fix proposal:** Save and restore `c.class` around `fl_class` (when `me != NONE`), setting `c.class = me`. Note that Bug 6's fix (pruning dead `FV_BIND`s after `J_IF`/`J_WHILE`/`J_DO`) also eliminates this trigger for dead pattern variables.

---

## Minor Observations

- **`engine/sem/java_flow.blood:232-236` (`var_at`):** Only `x`, `this.x`, and `(this).x` are recognized; qualified `Outer.this.x` / `C.this.x` returns `(NONE, NONE)`, so a constructor initializing a blank `final` field via `C.this.x = 1;` falsely reports `variable x might not have been initialized` at line 975.
- **`engine/sem/java_flow.blood:964-966` (`fl_class`):** Setting `init = false` for `static final` fields inside a constructor turns a constructor assignment into `"might already have been assigned"` instead of `"cannot assign a value to final variable"`, or suppresses the diagnostic if the static field was also uninitialized in static initializers.
- **`engine/sem/java_flow.blood:541, 823, 841`:** `J_FOREACH` (line 541) does not skip `UNDERSCORE` (unlike `fl_lambda` line 474 and `J_CATCH` line 841), and `J_FOREACH`, `J_TRY` resources, and `J_CATCH` do not check `already-defined` against enclosing locals or live pattern variables.
- **`engine/syn/java_bind.blood:77` (`JBind.pattern`):** Linear scan over `b.at` per `J_PAT` (performance only; `b.at` is already sorted and could use binary search like `JBind.any`).

---

## False Alarms Checked

1. **`engine/syn/java_bind.blood:46-58` — Single `[pat_a, pat_b)` exclusion gap per `L_BIND`:** Checked whether a pattern variable can have two non-punctuation gaps between disjoint visibility spans (which a single `[pat_a, pat_b)` in `scope.blood:63, 69` could not represent). Under JLS 21 §6.3.1–§6.3.2, every true-introduced variable flows contiguously into `&&` RHS / `?:` true-arm / `if` then-arm / `while` body / `for` update+body with at most one gap (`else { ... }`) before post-`if`; every false-introduced variable flows contiguously into `||` RHS with at most one gap before `else`/post-`if`/`while`/`for` (and `else` is contiguous with post-`if`). The only extra word gap is the `when` keyword in `case P s when cond`, where no identifier reference can sit. **Not a bug.**
2. **`engine/sem/java_flow.blood:268-289, 314, 319, 336-339` (`fl_check_merge`):** Verified against JLS 21 §6.3.1.1 (`&&`), §6.3.1.2 (`||`), and §6.3.1.4 (`?:`). Both `!(a instanceof String s) && !(b instanceof String s)`, `(a instanceof String s) || (b instanceof String s)`, and all six conflict conditions on `a ? b : c` are real compile-time errors in JLS 21. In `J_COND`, comparing `x.t` vs `y.t` (with `n2` / `n1` bounds) and `x.f` vs `y.f` covers all six JLS 21 §6.3.1.4 conditions (with `a`-true/`b` and `a`-false/`c` collisions already caught by `fl_bind_pat` line 439). **Not a bug.**
3. **`engine/sem/java_cover.blood:258-261` (`when true` treated as unguarded):** Verified against JLS 21 §14.11.1, which explicitly defines a case label as *unguarded* if it has no guard **or** its guard is a constant expression (§15.29) with value `true`. **Not a bug.**
4. **`engine/syn/java_bind.blood:249-250` (`switch_goes_on` setting `covers = true` for patterns/`case null`):** Under JLS 21 §14.11.2 / §14.22, any *valid* enhanced `switch` statement (one containing a pattern or `case null`) must be exhaustive; legacy `enum` switches without `default` correctly leave `covers = false`. **Not a bug for valid Java 21.**
5. **`engine/sem/java_flow.blood:799-804` (legacy enum `switch` without `default`):** Checked `engine/sem/java_check.blood:2822`, which downgrades `FULL_YES` to `FULL_NO` when `!fresh && defaults == 0`. **Not a bug.**
6. **`engine/sem/java_flow.blood:108, 617-628` (`full()` leaving `live` unchanged; `if (true)` / `if (false)` reachability):** Per JLS 21 §14.22, statements inside or after `if (true)` / `if (false)` remain reachable (conditional compilation rule). Leaving `live = 1` in `full()` also prevents `fs_join` (lines 102–106) from leaking pattern variables out of `(o instanceof String s) ? true : false`. **Not a bug.**
7. **`engine/sem/java_flow.blood:295, 345-350` (`J_CAST` omitted from the `fixed` check):** `fl_cond` line 345 handles `J_CAST` by recursing directly into `fl_cond` on the operand, preserving `k = 1` / `k = 2` for `(boolean) true` / `(boolean) false` while preserving caller `binds`. **Not a bug.**
8. **`engine/sem/java_flow.blood:749-759, 785` (colon-switch fall-through and subsequent groups):** `case 1: case String s:` has `f.s.live != 0` and is caught by `fl_pat_has_var`. After `case String s: break;`, line 785 drops `s` from `start.binds` so `case Integer s:` is accepted while local variables from `case 1:` remain in `f.names` with `ins` cleared and `un` set, matching JLS 21 §6.3.2 and §14.11. **Not a bug.**
9. **`engine/sem/java_flow.blood:760-771` (`start.un` not intersected with `g.f.un` after a `when` guard):** Per JLS 21 §16.2.9, a variable is [un]assigned before any guard iff it is [un]assigned after the selector expression, and per JLS 21 §14.11.1, any blank final variable used in a guard must already be definitely assigned before the guard. **Not a bug** (though explicitly checking that blank finals used in a guard are DA before the guard is not separately enforced in `fl_write`).
10. **`engine/sem/java_flow.blood:810-859` (`fl_try` abrupt exits, `untry`, and `c.stuck`):** `try`/`catch` exits are merged with `finally`'s `ins`/`un` when `finally` can complete normally and discarded (marking `c.stuck`) when `finally` cannot; `f.untry` tracks assignments across resources, `try`, and `catch` per JLS 21 §16.2.15; `J_TRY` child indexing matches `engine/syn/java_tree.blood:908-945`. **Not a bug.**
11. **`engine/syn/java_bind.blood:154-167` (`J_IF` pattern variable propagation):** Matches JLS 21 §6.3.2.2 (`if-then` introduces `f` iff `yes` cannot complete normally; `if-then-else` introduces `t` iff `yes` can and `no` cannot, and `f` iff `yes` cannot and `no` can). **Not a bug.**
