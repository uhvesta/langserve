# Primitive Pattern Edge-Case Audit (`fix/3e-ls-prim-pat-edge`)

Baseline: `fix/3e-ls-cov-dom-combined` (`5ce9b359`).
Scope: `jp_exact_prim_widens`, `jp_covers_in`, `jc_pat_covers`, `jp_dominates`, `jc_switch`, and directly called `jc_recpat` / `jc_full` / `J_IS` paths, checked against JLS 21 and JEP 455 / 488 / 507 (JDK 23/24/25 preview).

> Note: Pure-authoring pass. Blood code and tests were not compiled or executed here.

## Summary of Audited Functions

| Function | File / Lines | Status |
|---|---|---|
| `jp_exact_prim_widens` | `engine/sem/java_cover.blood:214-227` | Clean — matches JEP 455/488/507 §5.7.2 exactly across all 64 primitive pairs (8 identities + 16 lossless widenings; excludes `int->float`, `long->float`, `long->double`, `byte`/`short`↔`char`, narrowings, `boolean`↔numeric, non-primitives/unknown). |
| `jp_covers_in` | `engine/sem/java_cover.blood:236-385` | Consistent with `jp_exact_prim_widens` and `java_ver >= 23` gate. See documented divergences below. |
| `jc_pat_covers` | `engine/sem/java_check.blood:2863-2875` | Consistent with `jp_covers_in` and `jp_dominates` (identity always; exact primitive widening only when `java_ver >= 23`). See documented divergences below. |
| `jp_dominates` | `engine/sem/java_check.blood:2826-2852` | Consistent with `jc_pat_covers` and `jp_covers_in`. See `PT_ALL` record component note below. |
| `jc_recpat` | `engine/sem/java_check.blood:917-989` | **Fixed** (Bug 1 below). |
| `jc_switch` | `engine/sem/java_check.blood:2893-3143` | **Fixed** (Bugs 2 and 3 below). Additional minor/deferred gaps noted below. |

## Bugs Fixed in This Branch

1. **`Q.jc_recpat` (`engine/sem/java_check.blood:953-973`) — nested primitive/reference record component patterns on `java_ver >= 23`**
   - Previously rejected any component where `ct.name != pt.name` with `type-mismatch` and set `all_uncond = false` unconditionally across all Java versions.
   - Under JEP 455/488/507 (§5.7, §14.30.3), nested patterns such as `Num(long l)`, `Num(float f)`, `Num(byte b)`, `R(char c)` on `record R(byte b)`, `Num(Integer i)`, and `Box(int i)` on `record Box(Object o)` / `record Box(Integer i)` are valid on `java_ver >= 23`; only incompatible pairs (e.g., `boolean`↔numeric, `Box(byte)` on `Box(Integer)`, `Box(int)` on `Box(String)`, `Num(String)` on `Num(int)`) should report `type-mismatch`.
   - Furthermore, returning `all_uncond = false` for exact widening components like `Num(long l)` on `record Num(int n)` prevented `jc_switch` from reporting `dominated-label` on a following `default` or `Num(var x)` arm.
   - Fix: keep strict identity rejection when `!q.java_prim_pat()` (`java_ver <= 22` or `0`), also guarding against non-primitive types matching by `.name`. When `q.java_prim_pat()`, allow numeric↔numeric (rejecting `boolean`↔numeric) and keep `all_uncond = true` only when `jp_exact_prim_widens(ct, pt)` holds; for primitive↔reference, validate applicability via `q.java_casts(pt, ct)` and set `all_uncond = false` (aligned with `jp_covers_in`, `jc_pat_covers`, and `jp_dominates`).

2. **`Q.jc_switch` (`engine/sem/java_check.blood:2914`) — boxed `Boolean`/`Long`/`Float`/`Double` selectors with constant labels on `java_ver >= 23`**
   - Previously gated `bad-switch` with `(if on_prim { !prim_pat } else { plain && has_const_label })`, which still emitted false `bad-switch` errors on boxed `Boolean`, `Long`, `Float`, and `Double` switches with constant labels (and no patterns) when `java_ver >= 23`.
   - Under JEP 455/488/507 (§14.11), both primitive and boxed `boolean`/`Boolean`, `long`/`Long`, `float`/`Float`, `double`/`Double` are valid switch selectors with constant labels.
   - Fix: `!prim_pat && (on_prim || (plain && has_const_label))`.

3. **`Q.jc_switch` (`engine/sem/java_check.blood:2918, 3085-3089`) — duplicate `boolean`/`Boolean` case constants**
   - Previously only checked `JV_V_INT` and `JV_V_STR` for `duplicate-label`, missing duplicate `true` / `false` (`V_BOOL`) labels such as `case true -> 1; case true -> 2; default -> 3;`.
   - Fix: track seen boolean values with a separate `bool_seen: u8` bitmask (avoiding collision with `seen: Set<i64>` integer values) and report `duplicate-label` on repeats.

## Documented Divergences & Deferred Gaps (Not Modified)

- **Boxing and boxing+widening-reference unconditionality (JEP 455/488/507 §5.7.2, §14.30.3)**:
  Under JEP 455/488/507, boxing (`int -> Integer`) and boxing followed by widening reference (`int -> Number`, `int -> Object`) are unconditionally exact. In this codebase, `jp_covers_in` (`java_cover.blood:256`), `jp_dominates` (`java_check.blood:2838`), and `jc_pat_covers` (`java_check.blood:2870`) intentionally do not cross-cover between primitive and reference types; this behavior is explicitly asserted by existing tests in `java_cov_m5_prim_tests.blood`, `java_cover_med_tests.blood`, and `java_dom_exact_widen_tests.blood`, so it was left unchanged.
- **Guarded `when true` treated as unguarded (JLS §14.11.1, §14.11.1.1)**:
  Strict JLS treats any guarded case label (including `when true`) as not unconditional; this repo intentionally treats constant `when true` as unguarded in both `jc_full` (`java_cover.blood:477`) and `jc_switch` (`java_check.blood:2958`), as pinned by existing tests in `java_dom_keep_callers_tests.blood`, `java_flow_cover_fix_tests.blood`, and `java_14_tests.blood`.
- **`instanceof` with primitive types (`engine/sem/java_check.blood:1524-1526`)**:
  Still unconditionally rejects primitive `from` and primitive `to` even when `java_ver >= 23`. Not modified in this narrow switch/pattern-dominance pass.
- **`boolean`/`Boolean` switch with `case true`, `case false`, and `default` (JEP 455/488/507 §14.11.1)**:
  Not yet rejected as a compile-time error.
- **Non-`J_LIT` boolean constants in `jc_full` (`engine/sem/java_cover.blood:486-488`)**:
  `jc_full` only inserts `KW_TRUE`/`KW_FALSE` into `words` when `en.k == J_LIT`, so `case (true)` or a `final boolean` constant is not counted toward boolean exhaustiveness.
- **Exact selector-type matching for `long`/`float`/`double` case constants (JEP 455/488/507 §14.11.1)**:
  `jc_switch:3079` delegates to `jc_fit`, which allows widening primitive conversions (e.g., `int` literal `1` in a `double`/`float`/`long` switch).
- **Floating-point duplicate-label representation equivalence (`jc_const`)**:
  `int_value` does not represent `float`/`double` bit patterns, so representation-equivalent labels like `1.0f` and `0.999999999f` are not flagged as `duplicate-label`.
- **Non-exhaustive switch statements on `long`/`float`/`double`/`boolean` without patterns**:
  `jc_switch:3119` only sets `fresh = true` for switch expressions, pattern/null labels, and reference non-String/non-enum types.
- **Partial record pattern dominating nested `var` (`jp_dominates:2832`)**:
  Because `jp_of` lowers `var` to `PT_ALL` without retaining the component type, `jp_dominates(Pair(long, byte), Pair(var, byte))` returns `false` on `java_ver >= 23` (whereas fully unconditional record patterns like `Num(long)` before `Num(var)` are caught via `seen_rec_uncond`).
- **Selector `int` with `case null` (`jc_switch:3055`)**:
  `case null` skips type compatibility checking against primitive selectors.
