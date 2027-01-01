# Raw-Owner `java_subst(` Reconciliation (`stage/ls-wave4-plus5` Final)

> **Final status (`stage/ls-wave4-plus5`, pure-authoring / UNCOMPILED & UNRUN):**
> **89 `java_subst(` + 4 `ja_subst_val(` = 93 fixed · 137 safe/def/test · 0 / 226 STILL-OPEN.**
>
> All 43 previously remaining sites from the `605d150b` + `e0810abb` snapshot below are resolved on `stage/ls-wave4-plus5`:
> - **33 additional `java_subst(` fixed** (56 → **89**; +4 `ja_subst_val(` from `2d3c2852` = **93** total fixed):
>   - `e0810abb` (merged via `87d421bc`, already in the 56 baseline below): 3 P3 SAM sites in `engine/sem/java.blood` (`Q.java_open_in`, `Q.java_mark_ext_cap`).
>   - `ffdd4194` (merged via `0b5272a3`): 2 P3 sites in `engine/sem/java_infer.blood` (`Q.ja_open_result`: `:2404`, `:2407`).
>   - `106ddede` (merged via `6a97bf78`): 2 P2 sites in `engine/sem/java_lint_begin.blood` (`Q.jb_class`: `:72`, `Q.jb_return`: `:160`).
>   - `7806cfbc` (merged via `c479ebb9`): 6 P3 SAM sites in `engine/sem/java.blood` (`Q.java_binds_in`: `:3121`, `:3145`, `:3175`, `:3193`, `:3195`, `:3301`).
>   - `c8ec7ae0` (merged via `b6b4e186`): 2 P2 sites in `engine/sem/java_throw.blood` (`Q.ex_ctor_mref`: `:207`, `Q.ex_lax`: `:412` early return guarding `:425`).
>   - `d3904b8a` (merged via `459dbee8`): 11 P3 `own`/`f.args` sites in `engine/sem/java.blood` (`:2800`, `:3010`, `:3114`, `:3141`, `:3168`, `:3294`, `:3342`, `:3545`, `:3568`, `:3583`, `:3611`).
>   - `f4b21692` (merged via `bcc5e74b`): 10 additional unique P3 `own`/`f.args`/`own_args` sites in `engine/sem/java.blood` (`:3654`, `:3734`, `:3824`, `:3889`, `:3938`, `:4584`, `:4799`, `:6568`, `:6814`, `:6883`; `:3611` was already covered by `d3904b8a`).
>   - *(Also merged on `stage/ls-wave4-plus5`: `a166506a` via `c3da757a` for `java_val_types`, and `bcc21749` for JEP 512 field-only compact files — neither adds unguarded raw-owner `java_subst(` sites.)*
> - **10 remaining sites resolved safe / unreachable on raw owners** (127 → **137** safe/def/test/helper-def):
>   - `engine/sem/java_throw.blood` (5): `:290`, `:346`, `:355` (`Q.ex_of_call`, unreachable when `hraw` because `u0` is erased at `:268`), `:296` (`st2.r == u0.r` cannot match `Ty {}`), `:428` (`Q.ex_lax`, guarded by `:412` early return and `u.r == h.r` cannot match `Ty {}`).
>   - `engine/sem/java.blood` (5): `:3150` (`java_mentions(..., f.r, j)` cannot match `Ty {}`), `:3245` (`has_p0` requires `has_var(q0, f.r)` after `java_subst_raw` at `:3195`), `:3256` (`!has_r` continues at `:3253` after `java_subst_raw` at `:3193`), `:3506` and `:3838` (`st2.r == f.r` cannot match `Ty {}`).
> - **Total check:** `89 + 137 = 226`, **0 / 226 STILL-OPEN** (Blood code and tests remain UNCOMPILED/UNRUN).

---

*Historical snapshot below (reconciled against `stage/ls-wave4-raw5` + `sam3` prior to the merges above):*

- **Baseline sweep:** `docs/3d-raw-owner-subst-sweep.md` @ `7c4eb818` (measured against `17286b19`: **221** `java_subst(` lines, **95** real).
- **Reconciled target:** Combined Wave 4 state:
  - `stage/ls-wave4-raw5` @ `605d150b`
  - `fix/3d-ls-raw-subst-sam3` @ `e0810abb` (branches from `340a6005`; `engine/sem/java.blood` is identical between `340a6005` and `605d150b`)
- **Scope note:** Between `17286b19` and `605d150b`, `engine/sem/java_lint_begin.blood` was added with **4** new `java_subst(` lines (2 real, 2 safe), and `Q.java_subst_raw` added **1** internal `java_subst(` call body (`engine/sem/java.blood:659`). Total accounted `java_subst(` lines = `221 + 4 + 1 = 226` (223 grep matches at `605d150b` because 3 calls moved to `q.java_subst_raw`; 220 after merging `e0810abb`).
- **Status:** Pure-authoring reconciliation only (no `.blood` edits; uncompiled/unrun).

---

## 1. Exact Counts

| Bucket | Baseline (`7c4eb818`, 221) | New Post-Baseline (+5) | Combined (`605d150b` + `e0810abb`, 226) | At `605d150b` Alone |
|---|---:|---:|---:|---:|
| **FIXED (`java_subst(`)** | **56** (54 of 95 real + 2 extra*) | 0 | **56** (+4 `ja_subst_val` callers = **60**) | **53** (+4 = 57) |
| **STILL REMAINING** | **41** (of 95 real) | **2** (`java_lint_begin.blood`) | **43** | **46** |
| **SAFE / DEF / TEST / HELPER-DEF** | **124** (incl. `java_check:1113` resolved safe) | **3** (2 safe + 1 def body) | **127** | **127** |
| **Total** | **221** | **5** | **226** | **226** |

> \*The 2 extra fixed `java_subst(` sites were classified Safe/Secondary in `7c4eb818`: `engine/sem/java.blood:7289` (old `:7187`, fixed in `340a6005`) and `engine/sem/java_fx.blood:660` (old `:659`, fixed in `019dd8d2`).
>
> **Note:** `4` unguarded `ja_subst_val(` callers in `engine/sem/java_attr.blood` (`:1130`, `:1134`, `:1801`, `:1857`) were also fixed in `2d3c2852`. These are not `java_subst(` lines themselves, so they are tracked separately above.

---

## 2. FIXED Sites (56 `java_subst(` + 4 `ja_subst_val(` = 60)

Grouped by file and commit (line numbers shown at `605d150b`, with baseline `17286b19` line in parentheses where shifted):

### `engine/sem/java.blood` — 7 `java_subst(` fixed
- **`d0935b35`** (1, P0): `:4219` (old `:4174`, `Q.java_sam`) — added `raw_t` guard; also added `Q.java_subst_raw` helper at `:655`.
- **`1b2361bc`** (2, P2): `:5007` (old `:4962`, `Q.java_given`), `:7408` (old `:7305`, `Q.java_trace_ty` `L_LAMBDA`) — switched to `q.java_subst_raw`.
- **`340a6005`** (1, extra/safe in baseline): `:7289` (old `:7187`, `Q.java_trace_ty` mref) — switched to `q.java_subst_raw`.
- **`e0810abb`** *(not yet merged into `605d150b`)* (3, P3 SAM):
  - `:4795` (old `:4750`, `Q.java_open_in`) — switched to `q.java_subst_raw`.
  - `:6872` (old `:6771`, `Q.java_mark_ext_cap` `sam_ret`; `:6874` after `e0810abb` offset) — switched to `q.java_subst_raw`.
  - `:6882` (old `:6781`, `Q.java_mark_ext_cap` inner `given`; `:6885` after `e0810abb` offset) — switched to `q.java_subst_raw`.

### `engine/sem/java_attr.blood` — 4 `java_subst(` + 4 `ja_subst_val(` callers fixed
- **`d0935b35`** (1, P1): `:1465` (old `:1459`, `Q.ja_actual`) — swapped `if raw` before `if core.k != TY_VAR`.
- **`2d3c2852`** (3 `java_subst(` + 4 `ja_subst_val(`, P2):
  - `java_subst(`: `:1370` (old `:1366`, `Q.ja_asked`), `:1536` (old `:1524`, `Q.ja_spreads_memo`), `:1747` (old `:1732`, `Q.ja_inferred`).
  - `ja_subst_val(` callers: `:1130` (old `:1129`, `Q.ja_call`), `:1134` (old `:1133`, `Q.ja_call`), `:1801` (old `:1785`, `Q.jattr_mref`), `:1857` (old `:1840`, `Q.jattr_mref`).

### `engine/sem/java_check.blood` — 10 `java_subst(` fixed
- **`ff96daef`** (10, P2): `:1163` (old `:1162`, `Q.jc_recpat`), `:2291` (`:2288`), `:2316` (`:2312`), `:2351` (`:2347`), `:2377` (`:2373`), `:2410` (`:2406`), `:2420` (`:2416`), `:2434` (`:2430`), `:2511` (`:2507`), `:2533` (`:2529`) (`Q.jc_call_generics`).

### `engine/sem/java_decl.blood` — 1 `java_subst(` fixed
- **`1bc5bd1a`** (1, P1): `:2034` (old `:2033`, `Q.jc_decl`).

### `engine/sem/java_fx.blood` — 6 `java_subst(` fixed
- **`8b0776b5`** (5, P1): `:624` (old `:623`, `Q.jfx_callee` `depth == 0`), `:1154` (`:1152`), `:1176` (`:1174`), `:1194` (`:1191`), `:1308` (`:1305`) (`Q.jfx_sam_forward`).
- **`019dd8d2`** (1, extra/secondary in baseline): `:660` (old `:659`, `Q.jfx_callee` `depth > 0`).

### `engine/sem/java_infer.blood` — 5 `java_subst(` fixed
- **`6c2940df`** (5, P1/P2): `:1413` (old `:1228`, `Q.inf_call`), `:1435` (old `:1249`, `Q.inf_call`), `:1683` (old `:1495`, `Q.inf_thrown_vars`), `:1910` (old `:1721`, `Q.inf_thrown`), `:1976` (old `:1786`, `Q.ja_thrown`).

### `engine/sem/java_over.blood` — 13 `java_subst(` fixed
- **`3f9b868a`** (13, P1): `:136` (`Q.java_exact_gives`), `:701` (old `:691`, `Q.java_given_by`), `:1085` (old `:1086`, `Q.java_choose_in`), `:1507` (old `:1313`, `Q.java_takes`), `:1516` (old `:1321`, `Q.java_takes`), `:1672` (`:1475`), `:1673` (`:1476`), `:1678` (`:1479`), `:1679` (`:1480`) (`Q.java_sam_nearer`), `:2573` (old `:2345`, `Q.java_choose_j_in`), `:3285` (`:2854`), `:3287` (`:2855`) (`Q.java_mref_fits`), `:3372` (old `:2940`, `Q.java_mref`).

### `engine/sem/java_solve.blood` — 5 `java_subst(` fixed
- **`25cbe872`** (5, P2/P3): `:333` (old `:331`, `Q.ja_takes`), `:349` (old `:343`, `Q.ja_from_lambda`), `:353` (old `:344`, `Q.ja_from_lambda`), `:386` (old `:375`, `Q.ja_from_args`), `:474` (old `:456`, `Q.ja_from_target`).

### `engine/sem/java_throw.blood` — 5 `java_subst(` fixed
- **`072b72a0`** (5, P1): `:151` (old `:148`, `Q.ex_of`), `:266` (old `:261`, `Q.ex_of_call`), `:547` (old `:541`, `Q.ex_close_decl_throws`), `:739` (old `:731`, `Q.ex_against`), `:892` (old `:880`, `Q.ex_class`).

---

## 3. STILL REMAINING Sites (43 in Combined State)

All line numbers are exact at `605d150b` (baseline `17286b19` line in parentheses where different).

### P2 — `engine/sem/java_throw.blood` (7 sites, sweep item #20)

| `file:line` | Function | Snippet |
|---|---|---|
| `engine/sem/java_throw.blood:205` (old `:202`) | `Q.ex_ctor_mref` | `let p = java_plain(java_subst(p0, sam_own, sam.args))` |
| `engine/sem/java_throw.blood:288` (old `:283`) | `Q.ex_of_call` | `let pk = java_subst(pk_raw, own, h.args)` |
| `engine/sem/java_throw.blood:294` (old `:289`) | `Q.ex_of_call` | `let st2 = java_plain(java_subst(st, sam_own, sam.args))` |
| `engine/sem/java_throw.blood:344` (old `:339`) | `Q.ex_of_call` | `let elem_sam = q.java_sam(java_subst(ps[pi].arg(0), own, h.args)) is .Some(_)` |
| `engine/sem/java_throw.blood:353` (old `:348`) | `Q.ex_of_call` | `if (ak == J_LAMBDA || ak == J_MREF) && q.java_sam(java_subst(ps[pi], own, h.args)) is .Some(_) { continue }` |
| `engine/sem/java_throw.blood:421` (old `:416`) | `Q.ex_lax` | `let sam = q.java_sam(java_subst(pk_raw, h_own, h.args)) ?? continue` |
| `engine/sem/java_throw.blood:424` (old `:419`) | `Q.ex_lax` | `for t in ts { let u = java_plain(java_subst(t, own, sam.args)); if u.k == TY_VAR && u.r == h.r { c.lax.insert(ak) } }` |

### P2 — `engine/sem/java_lint_begin.blood` (2 **NEW** sites added in `9428af00`)

| `file:line` | Function | Snippet | Why empty-capable |
|---|---|---|---|
| `engine/sem/java_lint_begin.blood:66` | `Q.jb_class` | `if n.k == J_CLASS && n.x == JV_RECORD && y.pmax == 0 { for z in q.jp_parts(own) { if q.w.x.sym(z).h == y.h && (x.old || q.ju_converts(q.java_sig(z), java_subst(q.java_sig(x.r), u.r, u.args))) { s.no("a component of a record for a method") } } }` | Line 64 explicitly sets `raw: u.args.len() == 0 && q.java_arity(u.r) > 0`, so `u` can be raw. |
| `engine/sem/java_lint_begin.blood:150` | `Q.jb_return` | `let mine = java_subst(q.java_sig(it.r), it.own, it.args)` | From `Q.jb_impl` (`:141`), when `it.own` is a raw superclass, `it.args` is `q.line(li).kin[i].args` (empty while `java_arity(it.own) > 0`). |

### P3 — `engine/sem/java_infer.blood` (2 sites, sweep item #26)

| `file:line` | Function | Snippet |
|---|---|---|
| `engine/sem/java_infer.blood:2403` (old `:2213`) | `Q.ja_open_result` | `let g = java_subst(q.java_sig(f.r), of, f.args)` |
| `engine/sem/java_infer.blood:2406` (old `:2216`) | `Q.ja_open_result` | `for x in q.java_params_of(f.r) { ps.push(java_subst(x, of, f.args)) }` |

### P3 — `engine/sem/java.blood` (32 sites; 21 `own`/`f.args`/`own_args` + 11 SAM `m.args`)

#### `own`/`f.args`/`own_args` (21 sites)

| `file:line` | Function | Snippet |
|---|---|---|
| `engine/sem/java.blood:2799` (old `:2755`) | `Q.java_rte_fits_all` | `let bd_s = java_subst(bs[bi], own, fargs)` |
| `engine/sem/java.blood:3007` (old `:2963`) | `Q.java_again` | `let p = java_subst(ps[k], own, f.args)` |
| `engine/sem/java.blood:3109` (old `:3065`) | `Q.java_binds_in` | `if q.java_sam(java_subst(ps[k], own, f.args)) is .Some(m) {` |
| `engine/sem/java.blood:3135` (old `:3091`) | `Q.java_binds_in` | `if q.java_sam(java_subst(ps[k], own, f.args)) is .Some(m) {` |
| `engine/sem/java.blood:3160` (old `:3116`) | `Q.java_binds_in` | `let p = java_subst(p0, own, f.args)` |
| `engine/sem/java.blood:3285` (old `:3241`) | `Q.java_binds_in` | `let p_arg = java_subst(ps[k], own, f.args)` |
| `engine/sem/java.blood:3333` (old `:3289`) | `Q.java_binds_in` | `let bd2 = java_plain(java_subst(java_subst(bd, own, f.args), f.r, binds))` |
| `engine/sem/java.blood:3535` (old `:3491`) | `Q.java_binds_in` | `let b0 = if bs.len() > 0 { java_subst(bs[0], own, f.args) } else { Ty {} }` |
| `engine/sem/java.blood:3558` (old `:3514`) | `Q.java_binds_in` | `let b0 = java_subst(bs[0], own, f.args)` |
| `engine/sem/java.blood:3573` (old `:3529`) | `Q.java_binds_in` | `let b0 = java_subst(bs[0], own, f.args)` |
| `engine/sem/java.blood:3601` (old `:3557`) | `Q.java_binds_in` | `let b0 = java_subst(bs[0], own, f.args)` |
| `engine/sem/java.blood:3643` (old `:3599`) | `Q.java_want` | `let ret = java_subst(q.java_sig(f.r), own, f.args)` |
| `engine/sem/java.blood:3723` (old `:3679`) | `Q.java_want` | `let p_eff = java_subst(p0, own, f.args)` |
| `engine/sem/java.blood:3813` (old `:3769`) | `Q.java_want` | `let b0 = if bs.len() > 0 { java_subst(bs[0], own, f.args) } else { Ty {} }` |
| `engine/sem/java.blood:3878` (old `:3834`) | `Q.java_want` | `let b0 = if bs.len() == 1 { java_subst(bs[0], own, f.args) } else { Ty {} }` |
| `engine/sem/java.blood:3927` (old `:3883`) | `Q.java_want` | `let b0 = if bs.len() == 1 { java_subst(bs[0], own, f.args) } else { Ty {} }` |
| `engine/sem/java.blood:4572` (old `:4527`) | `Q.java_target_in` | `let t = java_subst(p, home, own_args)` |
| `engine/sem/java.blood:4787` (old `:4742`) | `Q.java_open_in` | `let p = java_subst(p0, own, f.args)` |
| `engine/sem/java.blood:6553` (old `:6452`) | `Q.java_cap_upper` | `let b = if own.file != NONE { java_subst(bs[0], own, own_args) } else { bs[0].clone() }` |
| `engine/sem/java.blood:6798` (old `:6697`) | `Q.java_mark_ext_cap` | `let ret = java_subst(q.java_sig(f.r), own, f.args)` |
| `engine/sem/java.blood:6867` (old `:6766`) | `Q.java_mark_ext_cap` | `let pk = java_subst(ps[k], own, f.args)` |

#### SAM `m.args` / `sam.args` (11 sites remaining after `e0810abb`)

| `file:line` | Function | Snippet |
|---|---|---|
| `engine/sem/java.blood:3115` (old `:3071`) | `Q.java_binds_in` | `for i in 0..at.len() - 1 { if i < qs.len() && at[i + 1] - 2 > at[i] { let t = q.java_type_at(cx, at[i], at[i + 1] - 2); q.java_unify(java_subst(qs[i], own2, m.args), t, f.r, mut binds, 0) } }` |
| `engine/sem/java.blood:3137` (old `:3093`) | `Q.java_binds_in` | `let r = java_subst(q.java_sig(m.r), from, m.args)` |
| `engine/sem/java.blood:3142` (old `:3098`) | `Q.java_binds_in` | `for x in qs { if java_mentions(java_subst(x, from, m.args), f.r, j) { given = true; break } }` |
| `engine/sem/java.blood:3167` (old `:3123`) | `Q.java_binds_in` | `for qx in q.java_params_of(m0.r) { if has_var(java_subst(qx, own0, m0.args), f.r) { indep = false; break } }` |
| `engine/sem/java.blood:3184` (old `:3140`) | `Q.java_binds_in` | `let r = java_subst(q.java_sig(m.r), own2, m.args)` |
| `engine/sem/java.blood:3186` (old `:3142`) | `Q.java_binds_in` | `let q0 = if qs.len() > 0 { java_subst(qs[0], own2, m.args) } else { Ty {} }` |
| `engine/sem/java.blood:3236` (old `:3192`) | `Q.java_binds_in` | `q.java_unify(java_subst(qs[pi], own2, m.args), mp_u, f.r, mut binds, 0)` |
| `engine/sem/java.blood:3247` (old `:3203`) | `Q.java_binds_in` | `for x in qs { given.push(java_plain(java_subst(java_subst(x, own2, m.args), f.r, binds))) }` |
| `engine/sem/java.blood:3292` (old `:3248`) | `Q.java_binds_in` | `let st2 = java_subst(st, sam_own, sam.args)` |
| `engine/sem/java.blood:3496` (old `:3452`) | `Q.java_binds_in` | `let st2 = java_plain(java_subst(st, sam_own, sam.args))` |
| `engine/sem/java.blood:3827` (old `:3783`) | `Q.java_want` | `let st2 = java_plain(java_subst(st, sam_own, sam.args))` |

*(At `605d150b` without `e0810abb` merged, `engine/sem/java.blood:4795`, `:6872`, and `:6882` are also still unguarded, making 46 remaining.)*

---

## 4. SAFE / NOT-APPLICABLE Sites (127 total)

| File | Safe / Def / Test / Helper-Def | Notes |
|---|---:|---|
| `engine/sem/java.blood` | 37 | 4 baseline defs (`:619`, `:631`, `:639`, `:645`) + 1 new `Q.java_subst_raw` body (`:659`) + 13 guarded + 19 remaining safe (`:7187 -> :7289` moved to Fixed above). |
| `engine/sem/java_infer.blood` | 23 | Unchanged from `7c4eb818` §6. |
| `engine/sem/java_decl.blood` | 20 | Unchanged from `7c4eb818` §6. |
| `engine/sem/java_check.blood` | 11 | 10 baseline safe + `:1113` (`Q.jc_check_reify`) **proven safe**: guarded by `if to.k == TY_INST && to.args.len() > 0` at `:1073`. |
| `engine/sem/java_attr.blood` | 8 | 6 baseline safe + 2 `Q.ja_subst_val` helper lines (`:991`, `:998`); all 4 unguarded raw callers fixed in `2d3c2852`, and `:1250` (`Q.ja_elem`) checks `!e.known() || has_unknown(e)` at `:1251`. |
| `engine/sem/java_solve.blood` | 8 | Unchanged from `7c4eb818` §6 (note `:744` shifted to `:764`). |
| `engine/sem/java_over.blood` | 5 | Unchanged from `7c4eb818` §6. |
| `engine/sem/relate.blood` | 4 | Unchanged (see §5 below). |
| `engine/sem/java_lint_unch.blood` | 3 | Unchanged from `7c4eb818` §6. |
| `engine/sem/java_throw.blood` | 2 | `:268` (old `:263`, method `binds`), `:315` (old `:310`, method `binds`). |
| `engine/sem/java_lint_begin.blood` | 2 | **NEW safe:** `:152` (caller `:73` checks `!theirs.raw`), `:153` (method type params with `q.java_self(it.r).args`). |
| `engine/sem/java_fx.blood` | 1 | `:1275` (old `:1272`, method `binds`; old `:659` moved to Fixed above). |
| `engine/sem/java_cover.blood` | 1 | `:335` (guarded by `t.args.len() > 0` else `q.java_erased`). |
| `engine/sem/java_ex.blood` | 1 | `:1388`. |
| `engine/sem/java_subst_wc_tests.blood` | 1 | Test file (`:27`). |
| **Total** | **127** | |

---

## 5. Secondary & Related Notes

- **Remaining §4 un-erased raw fallbacks (not `Ty {}`):**
  - `engine/sem/java_attr.blood:1014`, `:1018` (`Q.jattr_throws`) — unchanged.
  - `engine/sem/java_infer.blood:1637`, `:1638` (old `:1450`, `:1451`, `Q.inf_fun`) — unchanged (`s.no(51)` abort).
  - `engine/sem/relate.blood:245`, `:247` (`java_override_sig`) — unchanged.
  - `engine/sem/java.blood:2865` (old `:2821`, `Q.java_result`) — unchanged (erases after unless enclosing inner).
  - `engine/sem/java_solve.blood:764` (old `:744`, `ja_param_place`) — unchanged.
  - *(`engine/sem/java_fx.blood:660`, old `:659`, was fixed in `019dd8d2`.)*
- **`java_subst_own(` (4 sites):** All unchanged and safe (`engine/sem/java.blood:644`, `:2336`, `:2868`; `engine/sem/java_over.blood:871`).
- **Next recommended actions:**
  1. Merge `fix/3d-ls-raw-subst-sam3` (`e0810abb`) into the Wave 4 staging branch (closes 3 of the 14 P3 SAM sites in `java.blood`).
  2. Fix the **9 remaining P2 sites**: `java_throw.blood` (7) and `java_lint_begin.blood` (2 newly uncovered).
  3. Optionally sweep the remaining **34 P3 sites** (`java_infer.blood`: 2, `java.blood`: 32) using `q.java_subst_raw`.
