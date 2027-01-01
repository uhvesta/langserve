# JEP 512 `java.lang.IO` Release-Gating & `ct.sym` / `JdkLayer` Verification Notes

Scope: release-gating and `ct.sym` / `JdkLayer` verification requirements for `java.lang.IO` (JEP 512 final, JDK 25), plus a survey of how `langserve` currently handles other JDK-version-introduced `java.lang.*` classes (`java.lang.Record`, `java.lang.StringTemplate`).

Basis: JLS (including JEP 512 final), public Java SE 25 Javadoc for `java.lang.IO`, and repository code only. No OpenJDK/`javac` source was consulted. This environment is pure-authoring; **nothing was compiled or run** (no `blood`, `bb.sh`, `javac`, or `redeye`).

---

## 1. Specification Summary (JEP 512 Final & JDK 25 Javadoc)

In JDK 25, JEP 512 finalized *Compact Source Files and Instance Main Methods* and introduced `java.lang.IO` in module `java.base` (package `java.lang`):

- Declaration: `public final class IO extends Object` (no explicit `import` required in any Java source file because `java.lang.*` is implicitly imported on demand).
- Backed by `System.out` and `System.in` (changed from `java.io.Console` in earlier previews).
- Five public `static` methods:
  1. `public static void println()`
  2. `public static void println(Object obj)`
  3. `public static void print(Object obj)`
  4. `public static String readln()`
  5. `public static String readln(String prompt)`
- **No `printf` and no primitive overloads** (no `readInt`, etc.).
- **Key delta from previews (JEPs 445 / 463 / 477 / 495):**
  1. Moved from `java.io.IO` to `java.lang.IO`.
  2. **The static methods of `java.lang.IO` are NOT implicitly statically imported into compact source files.** Earlier previews (JDK 23 JEP 477, JDK 24 JEP 495) allowed bare `println(...)`; JEP 512 final removed this so compact source files evolve cleanly into ordinary classes without introducing a hidden static import. Callers must write `IO.println(...)` (or add an explicit `import static java.lang.IO.println;` / `import static java.lang.IO.*;`).
  3. Compact source files still implicitly have `import module java.base;` (JLS 7.5.5 / JEP 512), which brings in public top-level types from exported packages of `java.base` (such as `java.util.List`), **not** static methods.

---

## 2. How `langserve` Currently Gates JDK-Version-Introduced `java.lang.*` Classes

**Summary finding:** `langserve` has **no hardcoded `@since` / release table** for `java.lang.*` classes. Class availability by JDK release relies entirely on `JdkLayer` (`ct.sym` for `--release N < jdk`, `lib/modules` or `jmods/` for the JDK's own release). Language syntax/semantics around those features are gated explicitly on `q.w.proj.java_ver`.

| Class / Feature | Introduced | How `langserve` handles it | Key locations |
| --- | --- | --- | --- |
| `java.lang.Record` | JDK 16 | Unconditionally listed in `JAVA_CORE_LANG` (pre-fetch list), but `push_visible_class` guards on `w.jar_classes.contains(k)`, so it is only loaded when present in the active `JdkLayer`. The `extend-record` check resolves `q.java_lang("Record")` and only fires if `record_ref.k == TY_INST`. Record **syntax** (`record` keyword / decl) is explicitly gated on `java_ver == 0 \|\| java_ver >= 16`. | `engine/java_session.blood:201-214, 234-237, 245`; `engine/sem/java_decl.blood:446, 455-457, 587, 755-756, 4648` |
| `java.lang.StringTemplate` | Preview (withdrawn before JDK 23) | **Not present** anywhere in `engine/` or `docs/`. No special-casing or gating exists. | — |
| `java.lang.IO` | JDK 25 (JEP 512 final) | **Not present** anywhere in `engine/` or `docs/`. Not in `JAVA_CORE_LANG` (and does not need to be: `f.uses` already preloads referenced `java.lang.*` classes when present in `w.jar_classes`). | `engine/api.blood:2115-2121`; `engine/java_session.blood:266-269` |
| Compact source implicit `import module java.base;` | JDK 25 (JEP 512 final) | Already gated on `java_ver == 0 \|\| java_ver >= 25` and `Entry.bare && f.pkg.len == 0` (`java_bare` checks top-level `K_METHOD`/`K_FIELD`/`K_FUNC`). | `engine/idx/index.blood:44-45, 283, 346, 352-355`; `engine/api.blood:2062-2064, 2110-2113`; `engine/sem/java_ty.blood:1099-1100, 1127-1132`; `engine/sem/java.blood:2016` |
| Explicit `import module M;` | JDK 25 (JEP 511) | Emits `unsupported-feature` (`"module import declarations are not supported in -source $jv_mod"`) when `java_ver > 0 && java_ver < 25`. | `engine/sem/java_check.blood:3752-3759` |
| Flexible constructor bodies | JDK 25 (JEP 513) | Statements before `this(...)`/`super(...)` gated on `q.w.proj.java_ver >= 25`. | `engine/sem/java_decl.blood:2580` |

Note: `Entry.bare` compact-source declarations are also rejected with `unsupported-feature` (`"compact source files are not supported in -source $jv_mod"`) when `0 < java_ver < 25` (`engine/sem/java_check.blood:3760-3763`); otherwise `jd_check_implicit_stem` validates the filename stem (`engine/sem/java_check.blood:3764-3766`).

---

## 3. Resolution Under JDK 25 vs Rejection Under `--release 24`

### 3.1 `JdkLayer` and `ct.sym` release filtering

`Workspace.open_jdk` (`engine/api.blood:1880-1885`) calls `JdkLayer.open(ws.w.proj.java_home, ws.w.proj.java_ver, [], ws.jdk_cache)` (`engine/idx/jdk.blood:261-278`):

- `by_release = sig || n < jdk` (`engine/idx/jdk.blood:268`).
- Release character mapping (`engine/idx/jdk.blood:104-107`):
  - `DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"` (base 36, uppercase; covers releases up to 35).
  - `release_char(24)` → `'O'`
  - `release_char(25)` → `'P'`
- **JDK 25 (`release = 0` or `25` on a JDK 25 host):**
  - Default (`sig = false`): reads `lib/modules` (or `jmods/*.jmod` fallback) directly, which includes `java/lang/IO.class`.
  - With `sig = true`: `gather_sig` → `sig_found(cd, 25)` (`engine/idx/jdk.blood:345-378`) accepts `ct.sym` `.sig` entries whose `RELEASES/` prefix contains `'P'`, including `java/lang/IO.sig`.
- **`--release 24` on a JDK 25 host (`release = 24`, `jdk = 25`):**
  - `by_release = true`, so `gather_sig` → `sig_found(cd, 24)` accepts only entries whose `RELEASES/` prefix contains `'O'`.
  - Because `java.lang.IO` was introduced in JDK 25, its `ct.sym` entry has `'P'` (not `'O'`), so `java.lang.IO` is **absent from `JdkLayer.tops`** and therefore absent from `World.jar_classes`.
- **Disk cache note:** `JdkLayer.open` hashes `home`, `n`, `by_release`, and `more` into the cache filename and stamps `lib/ct.sym`, `lib/modules`, and `jmods/java.base.jmod` (`engine/idx/jdk.blood:270-285`), so `--release 24` and `--release 25` cannot collide in cache.

### 3.2 Name resolution path under JDK 25

In `engine/sem/java.blood:2020-2038`:

1. `IO` is looked up in `my_pkg`, then `JAVA_LANG` (`q.java_find(JAVA_LANG, h, NONE)`).
2. Because `java.lang.IO` is `public final` in `java.lang`, it resolves via the implicit `java.lang.*` on-demand import (same precedence as explicit star imports, JLS 7.5.2) in **both** ordinary classes and compact source files — independently of `import module java.base;`.
3. `IO.println(...)`, `IO.print(...)`, and `IO.readln(...)` resolve as static methods on `java.lang.IO` without requiring any `import`.

### 3.3 Subtle `Q.java_newer` interaction

`Q.java_newer` (`engine/sem/java.blood:112-116`) returns `true` when `java_ver > 0 && java_ver < jdk_ver`, `e.external`, and `e.path.contains(".jmod/")`.

- `JdkLayer.class_from` (`engine/idx/jdk.blood:690-691`) formats virtual paths as `"langserve:/jar/${mod}@${release}.jmod/$name.java"` for `ct.sym` entries as well as `"langserve:/jar/${mod}.jmod/$name.java"` for `lib/modules`/`jmods/`.
- Under a real JDK 25 `--release 24`, `ct.sym` prevents `java.lang.IO` from being in `l.tops` at all, so `java_newer` never fires for it.
- In a synthetic world where `java.lang.IO` **is** loaded from a `.jmod/` path while `java_ver = 24 < jdk_ver = 25`, `engine/sem/java.blood:2025` sets `lang_newer = true` (deferring `java.lang.IO` behind explicit star imports and module imports), and `java_check.blood:2214` / `java_decl.blood:1064,1357,1490,5765` skip ambiguity/override checks on it. Tests for `--release 24` rejection must therefore omit `java/lang/IO` from the release-24 world (matching `ct.sym`) rather than relying on `java_newer`.

### 3.4 Diagnostics under `--release 24` (and gap for bare calls)

- `import java.lang.IO;` when `IO` is absent → `unresolved-import` (`"cannot find class 'java.lang.IO'"`, `engine/sem/check.blood:491-493`).
- `IO` in a declaration type position (field, parameter, return type, `extends`) when `IO` is absent → `undefined` (`"cannot find symbol: class IO"`, `engine/sem/java_decl.blood:3397, 3424, 3436, 3446`).
- **Known diagnostic gap:** `jc_call` (`engine/sem/java_check.blood:2230`) returns silently on `if h.def != DEF_SYM || h.weak { return }` when `from == 0` (bare call with no receiver). Consequently, an unresolved bare `println("hi")` or `IO.println("hi")` where `IO` is unresolved does **not** currently guarantee an error diagnostic from `check(...)`; pure tests must assert on resolution (`q.java_name` / `q.java_ref` returning `DEF_ABSENT` rather than `DEF_SYM`).

---

## 4. Why Bare `println(...)` Must Fail (No Implicit Static Import)

Per JEP 512 final:

- `IO` is in `java.lang` (implicitly imported as a **type**), **not** statically imported as members.
- Even in a compact source file (`Entry.bare == true`, `f.pkg.len == 0`), `langserve` must **not** synthesize an implicit `import static java.lang.IO.*;`.
- Verified in current code:
  - `engine/sem/java_ty.blood:1127-1132` adds only `mod_names.push("java.base")` for compact source files — nothing is added to `static_exact` or `static_stars`.
  - `engine/sem/java_over.blood:3114-3160` checks top-level `K_METHOD` declarations in the compact source file (`tops`), then `java.lang.Object`, then only explicit `static_exact` and `static_stars` imports.
  - Neither `engine/sem/java.blood` nor `engine/api.blood` injects any implicit static import for `IO`.
- Expected outcomes under JDK 25:
  - `void main() { IO.println("hi"); }` → **resolves** (`DEF_SYM` to `java.lang.IO.println(Object)`).
  - `void main() { println("hi"); }` → **fails to resolve** (`DEF_ABSENT`, no `DEF_SYM`).
  - `import static java.lang.IO.println; void main() { println("hi"); }` → **resolves**.
  - `import static java.lang.IO.*; void main() { println("hi"); }` → **resolves**.
  - `void println(String s) {} void main() { println("hi"); }` → **resolves** to the compact source file's own top-level method.
  - `class Main { static void main(String[] args) { println("hi"); } }` → **fails to resolve** (`DEF_ABSENT`).
  - `import java.io.IO;` → **fails** (`unresolved-import`; preview package `java.io.IO` does not exist in JDK 25 final).

---

## 5. Verification Needs Once JDK 25 `ct.sym` Is Available

### 5.1 Live `jdkapi` comparison

`tests/jdkapi/compare.py:73` currently defaults `-r` to `"8,11,17,21,24"`. Once a JDK 25 installation is available:

1. Run `compare.py` with `-r 8,11,17,21,24,25,0` against the JDK 25 home (and check `-r 25` specifically to compare `ct.sym` entry `'P'` against `lib/modules` release `0`).
2. Confirm for `java.lang.IO`:
   - Present in release `25` (`'P'`) and release `0` (`lib/modules`), **absent** in release `24` (`'O'`).
   - Flags: `public final`, superclass `java.lang.Object`, no interfaces.
   - Exact 5 static methods and erased descriptors: `print(Ljava/lang/Object;)V`, `println()V`, `println(Ljava/lang/Object;)V`, `readln()Ljava/lang/String;`, `readln(Ljava/lang/String;)Ljava/lang/String;`.
   - No `java.io.IO` entry in release `24` or `25`.
3. Consider adding `25` to the default `-r` list in `tests/jdkapi/compare.py` (only after verifying on a JDK 25 host, since older JDKs would fail on release 25).
4. Separately verify whether `javac 25` emits `cannot find symbol: method println(String)` on bare `println(...)` and decide whether `jc_call` (`engine/sem/java_check.blood:2230`) should emit a diagnostic for unresolved bare calls.

### 5.2 Exact pure cached test cases to add

All tests below run offline without a JDK using existing repo helpers (`jmip4_world`, `jmip4_mod`, `jmip4_put`, `jmip4_lookup`, `jmip4_count` from `engine/spec/java_mod_import_tests.blood`, and synthetic central-directory builders matching `engine/idx/jdk_cache_modver_tests.blood` / `engine/idx/pf_start_pr3_tests.blood`).

Stub source for JDK 25 `java/lang/IO.java` (from public Java SE 25 Javadoc):

```java
package java.lang;
public final class IO {
    private IO() {}
    public static void println() {}
    public static void println(Object obj) {}
    public static void print(Object obj) {}
    public static String readln() { return null; }
    public static String readln(String prompt) { return null; }
}
```

#### Test A — `engine/idx/`: `release_char` and `sig_found` filter `java/lang/IO.sig` to release 25 (`'P'`) vs 24 (`'O'`)
- Assert `release_char(24) == 'O'` and `release_char(25) == 'P'`.
- Build a minimal synthetic ZIP central directory containing:
  - `OP/java.base/java/lang/Object.sig`
  - `P/java.base/java/lang/IO.sig`
  - `OP/java.base/module-info.sig`
- Assert:
  - `sig_found(cd, 24)` contains `java/lang/Object` (key `binary_key("java/lang/Object")`) and does **not** contain `java/lang/IO`.
  - `sig_found(cd, 25)` contains **both** `java/lang/Object` and `java/lang/IO`.

#### Test B — `engine/spec/java_mod_import_tests.blood`: `java.lang.IO` resolves under JDK 25 without import (ordinary class & compact source file)
- World via `jmip4_world(25)` (and repeat for `jmip4_world(0)`), with `java.base` exporting `["java/lang"]` and stubs for `Object`, `String`, and `IO`.
- Case B1 (compact source file): `void main() { IO.println("hi"); IO.println(); IO.print("x"); String s = IO.readln(); String p = IO.readln("> "); }`
  - Assert `jmip4_lookup(mut q, fid, "IO")` returns `(true, false, "/jdk/src/java/lang/IO.java")`.
  - Assert each `IO.<method>(...)` call resolves via `q.java_ref` to `DEF_SYM` owned by `java.lang.IO`.
- Case B2 (ordinary class): `class Main { void f() { IO.println("hi"); } }`
  - Assert `IO` resolves to `/jdk/src/java/lang/IO.java` without any `import` statement (confirms `java.lang.*` on-demand import, not only compact-source `import module java.base;`).

#### Test C — `engine/spec/java_mod_import_tests.blood`: `java.lang.IO` rejected under `--release 24`
- World via `jmip4_world(24)` with `java.base` exporting `["java/lang"]` and stubs for `Object` and `String` **only** (mirroring `ct.sym` release 24 omitting `java/lang/IO.sig`).
- Assert:
  - `jmip4_lookup(mut q, fid, "IO")` returns `(false, _, _)`.
  - `import java.lang.IO;\nclass Main {}` produces `unresolved-import` (`count == 1`).
  - `class Main { IO x; }` produces `undefined` (`cannot find symbol: class IO`).

#### Test D — `engine/spec/java_mod_import_tests.blood`: bare `println(...)` fails in compact source file and ordinary class (no implicit static import)
- World via `jmip4_world(25)` with `Object`, `String`, and `IO` stubs.
- Case D1 (compact source file, no static import): `void main() { println("hi"); }`
  - Assert `println` call resolves to `DEF_ABSENT` (not `DEF_SYM`).
- Case D2 (ordinary class, no static import): `class Main { void f() { println("hi"); } }`
  - Assert `println` call resolves to `DEF_ABSENT`.
- Case D3 (explicit single static import): `import static java.lang.IO.println;\nvoid main() { println("hi"); }`
  - Assert `println` call resolves to `DEF_SYM` on `java.lang.IO`.
- Case D4 (explicit star static import): `import static java.lang.IO.*;\nvoid main() { readln(); }`
  - Assert `readln` call resolves to `DEF_SYM` on `java.lang.IO`.
- Case D5 (local helper in compact source file): `void println(String s) {}\nvoid main() { println("hi"); }`
  - Assert `println` call resolves to `DEF_SYM` in `Main.java` (not `java.lang.IO`).

#### Test E — `engine/spec/java_mod_import_tests.blood`: preview `java.io.IO` rejected under JDK 25
- World via `jmip4_world(25)` with `java.base` exporting `["java/lang", "java/io"]`, `java/lang/IO.java` present, and no `java/io/IO.java`.
- `import java.io.IO;\nclass Main {}`
  - Assert `unresolved-import` (`count == 1`), confirming preview `java.io.IO` is not aliased to `java.lang.IO`.

#### Optional Test F — `java_ver = 24` shadowing interaction if `IO` leaks from `.jmod/`
- Document/test explicitly only if a regression is suspected: in a world with `jdk_ver = 25`, `java_ver = 24`, and a file path matching `langserve:/jar/java.base.jmod/java/lang/IO.java`, verify `q.java_newer(io_ref)` is `true` so `java.lang.IO` does not mask an explicit star/module import `IO`.
