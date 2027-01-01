# Deep Audit of Wave 3 `-Xlint` Checks (`81cc32b6`)

Scope: the 7 enabled Wave 3 `-Xlint` checks (`divzero`, `empty`, `fallthrough`, `finally`, `overrides`, `serial`, `static`) across:
- `engine/sem/java_lint_begin.blood`
- `engine/sem/java_lint_class.blood`
- `engine/sem/java_lint_more.blood`

Basis: JLS, public `javac` 24 CLI documentation, and repository code only. No OpenJDK/javac source was consulted. This environment is pure-authoring; **all Blood edits and tests are UNCOMPILED/UNRUN**.

## Fixed (100%-Certain Bug)

### 1. `finally` / `fallthrough` — `jm_target` fails to unwrap stacked labels for `continue`
- **Where:** `engine/sem/java_lint_more.blood:153` (`jm_target`)
- **Bug:** On stacked labels such as `L1: L2: do { continue L1; } while (b);`, when `p` matches `L1`, `last` is the inner `J_LABEL` node (`L2`), not the `J_DO` loop node. Because `jm_ends` calls `jm_left(cx, mut a, b, id, J_CONTINUE)` with `out = id` (the `J_DO` node), `jm_target(...) == out` returns `false`.
  - **False positive (`finally`):** `try {} finally { L1: L2: do { continue L1; } while (b); }` wrongly warns `[finally] finally clause cannot complete normally`.
  - **False negative (`fallthrough`):** `switch (x) { case 1: L1: L2: do { continue L1; } while (b); case 2: break; }` wrongly omits `[fallthrough] possible fall-through into case`.
- **Fix:** Unwrap consecutive `J_LABEL` nodes (guarding `n > 0`) on labeled `continue`, matching `engine/sem/java_flow.blood:804-805`.
- **Tests:** `langserve.java/lint_deep_jm_target_stacked_labels` in `engine/spec/java_lint_deep_tests.blood`.

## Findings to Verify vs `javac 24` (Not Changed Speculatively)

### `divzero` (`engine/sem/java_lint_more.blood:67-74`)
- Floating-point divisors (`1.0 / 0.0`, `1.0f / 0.0f`, `1.0f % 0.0f`, `1 / 0.0`) are already excluded because `c.rank()` is `3` or `4`.
- Compound `/=` and `%=` are both handled (`pk("/=") & 255 == JM_DIV`, `pk("%=") & 255 == JM_MOD`).
- **Verify:** `1.0 / 0`, `1.0f / 0`, `d / 0`, and `d /= 0` (floating-point LHS, integer constant `0` RHS). Under JLS 15.17.2/15.17.3/5.6.2, binary numeric promotion converts `0` to `0.0`/`0.0f` and produces IEEE 754 `Infinity`/`-Infinity`/`NaN` without throwing. `jm_divzero` intentionally ignores the LHS type per its doc comment (`what is divided does not matter`); confirm whether `javac 24` warns on `1.0 / 0` before changing.

### `empty` (`engine/sem/java_lint_more.blood:24-27`)
- Correctly flags `if (b);` (`n.n == 2`, `kid(n, 1).k == J_EMPTY`) and skips `if (b) {}`, `if (b) { ; }`, and `if (b); else {}`.
- **Minor edge:** `if (b) L: ;` has `kid(n, 1).k == J_LABEL`, not `J_EMPTY` (not flagged).

### `fallthrough` & `finally` (`engine/sem/java_lint_more.blood:29-33, 76-171`)
- `yield`, `throw`, `return`, `break`, and `continue` all return `false` from `jm_ends` (no false positives).
- Arrow rules (`case ->`) return early (`c.f & JF_ARROW != 0`); empty fall-through groups (`case 1: case 2: break;`) are skipped (`from >= before.n`); guarded pattern labels (`when`) advance `from` past the guard expression.
- **Verify (`fallthrough`):** exact diagnostic wording when falling through into `default:` (`"possible fall-through into case"`).
- **Note (`fallthrough`):** `/* fall through */` comments are deliberately ignored (`/// A comment that says so does not count.`).
- **Subtle gap (`jm_true`, line 132):** returns `false` when `q.jattr_const` returns `JConst.Unknown`, instead of propagating `s.no(...)`. Could misclassify reachability for loops whose condition references an unresolved constant field.

### `overrides` (`engine/sem/java_lint_class.blood:64-82`)
- Checks plain classes (`K_CLASS && flags & S_RECORD == 0`) and anonymous classes (`J_BODY` under `J_NEW`), skipping `enum`, `record`, and `interface`.
- Checks `equals(Object)` (non-static, non-abstract, 1 parameter of `java.lang.Object`) and walks `kin_r` skipping interfaces and `java.lang.Object` for `hashCode()`.
- **Verify:** `jk_method(up, JLK_HASHCODE, 0)` does not filter `S_ABSTRACT` `hashCode()` declarations in an abstract superclass (JLS 8.4.8.1 permits an abstract method to override `Object.hashCode()`).
- Note: `jl_name` already formats anonymous classes as `"<anonymous ...>"`.

### `serial` (`engine/sem/java_lint_class.blood:84-206`)
- Correctly skips interfaces, skips missing-`serialVersionUID`/non-serializable-field warnings on `record` and `enum` (bailing out with `s.no(...)` if explicit `serialVersionUID` or serialization hook methods exist), checks `abstract` `Serializable` classes, and skips anonymous classes (`J_BODY`), matching `javac` (JDK-7152104).
- **Verify:**
  - `serialVersionUID` missing `final` (lines 156-162): emits both `"must be declared static final"` and `"must be constant"` because `c` defaults to `JConst.None` when `!last`.
  - `Externalizable` missing public no-arg ctor (lines 141-142): bails out with `s.no("two warnings of an Externalizable class")` when `serialVersionUID` is also missing, and uses `"an Externalizable class needs a public no-arg constructor"` otherwise.
  - `serialPersistentFields` lookback (line 120): fixed `cx.toks[v.t.to_u64() - 3]` bails out conservatively for C-style brackets (`ObjectStreamField serialPersistentFields[]`), type-annotated arrays, or multi-declarator fields.
  - Non-serializable field checks (lines 95-103, 165-174): verify `javac 24` parity for non-serializable interface / `abstract` field types and `TY_VAR` bounds (`jk_writes` returns `.Some(true)` if *any* bound is `Serializable`).

### `static` (`engine/sem/java_lint_more.blood:46-65`)
- Static imports (`import static p.Lib.F;`, `g()`, `Inner.K`) and type-qualified accesses (`Lib.F`, `Lib.g()`, `Lib.Inner.K`) are properly skipped: bare `J_NAME` / `J_CALL` without `JF_RECV` never enter `jm_static`, and `JN_TYPE`/`JN_PKG` receivers return early.
- Instance expressions (including `this`, `super`, `Outer.this`, calls, casts, and array indexing) are flagged when accessing static fields, static methods, enum constants (`K_VARIANT`), or interface fields.
- `jl_caret` handles explicit type arguments (`x.<T>m()`) via `back_angles_of`.

### `java_lint_begin.blood` (supporting pass)
- Orders supertypes by distance from `Object` descending then name ascending; methods last-first.
- Conservatively calls `s.no(...)` for record components implementing deprecated/unchecked-return interface methods and for interfaces also directly implemented by the superclass.
- **Note:** `jb_own` (line 125) does not filter `S_ABSTRACT`, so verify behavior when an abstract superclass redeclares an interface method.
