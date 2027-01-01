# Audit of `engine/idx/{jdk,jar,shelf}.blood`

Static audit against the JVMS, JLS, ZIP, JEP 238 (multi-release JARs), JEP 261 (root modules), and JImage specifications, plus codebase callers (`engine/idx/class_facts.blood`, `engine/idx/jar_cache.blood`, `engine/java_session.blood`, `engine/api.blood`, `engine/sem/java.blood`, `engine/sem/java_anno.blood`, `engine/sem/java_attr.blood`).

Base commit: `6bcdb06d`. No code files were modified; no compiler or test binaries were run.

## Summary

| ID | Severity | Location | Issue |
| --- | --- | --- | --- |
| B1 | High | `engine/idx/jar.blood:65-74` | Multi-release JARs (`META-INF/versions/`) are neither filtered nor applied; versioned classes pollute `j.dir`/`j.tops` as bogus packages |
| B2 | Medium | `engine/idx/jar.blood:66-69` | `.jmod` loader strips 8 bytes from any `.class` entry without verifying the `classes/` prefix |
| B3 | Medium | `engine/idx/jar.blood:392-393, 467, 541` | Sticky `r.bad` flag from `marks()` aborts parsing of remaining fields, methods, and class attributes (or drops `@interface` classes) |
| B4 | Medium | `engine/idx/jar.blood:233-242, 324-327, 410-411, 595, 681-683` | Legal `$` characters in top-level/member class names cause dropped entries, key mismatches with `binary_key`, and corrupted printed names |
| B5 | Medium | `engine/idx/jar.blood:695` | `abstract` modifier illegally emitted on `enum` declarations with constant-specific class bodies |
| B6 | Medium | `engine/idx/jdk.blood:310, 326, 343-344` | Hardcoded 330-byte local-header read silently drops `ct.sym`/`.jmod` entries when `file_name_len + extra_len > 300` |
| B7 | Medium | `engine/idx/shelf.blood:148-162` | `Workspace.patch_sources` does not call `own_java`, letting stale JAR classes remain in `jar_classes` when a source adds a class |
| B8 | Low-Medium | `engine/idx/jar.blood:302, 352` | Empty `j.bytes(m)` entries are pushed to `unit`, suppressing the `private static class` shadowing stub |
| B9 | Low | `engine/idx/jar.blood:410-416` | `InnerClasses` discards `outer_class_info_index` and `inner_name_index`, relying solely on `$` + `> '9'` |
| B10 | Low | `engine/idx/jar.blood:478-493` | `Mem.set_const` ignores `ACC_STATIC` and does not validate constant-pool tag vs field descriptor |
| B11 | Low | `engine/idx/jar.blood:118-122` | `zip_directory_at` breaks early instead of continuing on a false `PK\x05\x06` inside a ZIP comment |
| B12 | Low | `engine/idx/jar.blood:462-471` | `members()` inner attribute loop omits `if r.bad { return out }` |
| B13 | Low | `engine/idx/jar.blood:402` | `Record` component attribute skip does not check `r.i + l <= end` |
| B14 | Low | `engine/idx/jdk.blood:225` | `system-modules` line split does not strip `\r` |
| B15 | Low | `engine/idx/jar.blood:83-87` | `Jar.of_files` pushes to `tops` without checking `j.dir.len() > at` |
| B16 | Low | `engine/idx/shelf.blood:36-46` | `file_mark` folds directory entries with order-dependent `wyhash` over `Fs.list` |
| B17 | Low | `engine/idx/shelf.blood:193-197` | `load_kept` only prefetches supertypes of `facts[0]` (the top-level class), not nested classes |

---

## Verified Real Bugs

### B1 — Multi-release JARs (`META-INF/versions/`) ignored and mis-indexed (High)

- **Location:** `engine/idx/jar.blood:65-74` (also `top_class` at `engine/idx/jar.blood:233-242`).
- **Spec:** JEP 238 / JAR File Specification ("Multi-Release JAR Files"); JLS §3.8 & §7.4 (package identifiers cannot contain `-`).
- **Details:** `Jar.open_uncached` inserts every entry ending in `.class` without skipping `META-INF/` or inspecting `META-INF/MANIFEST.MF` for `Multi-Release: true`. `top_class` only rejects `$` and `-` after the last `/`, so entries under `META-INF/versions/<N>/` pass.
- **Concrete failure scenario:** A multi-release dependency JAR containing `com/example/Foo.class` and `META-INF/versions/11/com/example/Foo.class` (or a version-only class `META-INF/versions/11/com/example/Bar.class`):
  1. Adds a bogus top-level entry with package `META-INF.versions.11.com.example` to `j.dir` and `j.tops`.
  2. Leaves the Java 8 base `com/example/Foo.class` active even when compiling for `--release 11+`.
  3. Leaves `com.example.Bar` completely invisible under its real package.
- **Minimal fix:** Skip `META-INF/` entries during the base pass. When a target release `r >= 9` is supplied and `META-INF/MANIFEST.MF` specifies `Multi-Release: true`, collect `META-INF/versions/<v>/<path>.class` with `9 <= v <= r` and replace `j.dir` (adding to `j.tops` if absent) with the highest `v <= r` for each class path.

### B2 — `.jmod` loader strips 8 bytes without checking `classes/` prefix (Medium)

- **Location:** `engine/idx/jar.blood:66-69` (also reachable from `JdkLayer.take_own` at `engine/idx/jdk.blood:255`).
- **Spec:** `.jmod` archive layout (class files live under `classes/`; other top-level directories hold `lib/`, `bin/`, `conf/`, `legal/`, `include/`, `man/`).
- **Details:** `let skip: u64 = if jmod { 8 } else { 0 }` is applied to every ZIP entry ending in `.class` with `n > 14`, without verifying `std.bytes.eq(name[0..8], b"classes/")`.
- **Concrete failure scenario:** A `.jmod` containing any non-`classes/` entry whose path ends in `.class` (e.g., `legal/foo/bar.class` or `res/pkg/Helper.class`) is indexed under the truncated name `o/bar` or `Helper` (or corrupt package name).
- **Minimal fix:**
  ```blood
  if n > skip + 6 && std.bytes.eq(name[n - 6..], b".class") && (!jmod || std.bytes.eq(name[0..8], b"classes/")) {
  ```

### B3 — Sticky `r.bad` flag from `marks()` aborts classfile parsing (Medium)

- **Location:** `engine/idx/jar.blood:392-393`, `467`, `540-546` (`Rd.skip_value`), `456`, `386`.
- **Spec:** JVMS §4.7.16 / §4.7.17 (`RuntimeVisibleAnnotations`, `RuntimeInvisibleAnnotations`).
- **Details:** `Rd.skip_value` sets `r.bad = true` on `depth > 20` or past-EOF reads. Both `ClassFile.read` (line 393, line 420) and `members()` (line 470) restore `r.i = end` (or `from`), **but do not clear `r.bad`** or pass a bounded sub-slice reader.
- **Concrete failure scenario:**
  1. A field or method carries a valid annotation nested 21+ levels deep (e.g., nested `@Annotation` values) or a malformed annotation attribute. `marks()` sets `r.bad = true`. On the next iteration of `members()` (line 456), `if r.bad { return out }` returns immediately, silently dropping all remaining fields, all methods, and all class attributes (`InnerClasses`, `PermittedSubclasses`, `Record`, `Signature`, `RuntimeVisibleAnnotations`).
  2. On an `@interface` class, if `marks()` sets `r.bad = true` on `RuntimeVisibleAnnotations`, `AnnoSays.read` (line 555) returns immediately (losing `@Retention`/`@Target`/`@Repeatable`), and the next class attribute iteration (line 386) returns `.None`, dropping the entire class.
- **Minimal fix:** Pass a bounded child reader `Rd { b: r.b[from..end], i: 0, bad: false }` (guarded by `end <= r.b.len`) to `marks()` and `AnnoSays.read()`.

### B4 — Legal `$` characters in class names dropped, mismatched, or misprinted (Medium)

- **Location:**
  - `engine/idx/jar.blood:233-242` (`top_class`)
  - `engine/idx/jar.blood:324-327` (`nested_in`)
  - `engine/idx/jar.blood:410-411` (`InnerClasses` discarding `outer_class_info_index` and `inner_name_index`)
  - `engine/idx/jar.blood:595` (`dots`)
  - `engine/idx/jar.blood:681-683` (`ClassFile.print` computing `simple`)
  - Cross-reference: `engine/java_session.blood:39` (`binary_key`)
- **Spec:** JLS §3.8 (Identifiers may start with or contain `$`); JVMS §4.7.6 (`InnerClasses` stores exact `outer_class_info_index` and `inner_name_index`).
- **Concrete failure scenarios:**
  1. A top-level class `p/$Foo` is rejected by `top_class` (line 237 rejects any `$`), even though `binary_key("p/$Foo")` (`engine/java_session.blood:39`) explicitly allows a leading `$` (`end == c`) and returns `class_key(hash("p"), hash("$Foo"))`. Thus `p/$Foo` can never be found.
  2. A top-level class `p/Foo$Bar` is rejected by `top_class`, and even when printed directly, `ClassFile.print` (line 682) slices after `$` and emits `class Bar` instead of `class Foo$Bar`.
  3. A member class `Outer$$Helper` (simple name `$Helper`) is rejected by `nested_in` because `'$'` (ASCII 36) `<= '9'` (ASCII 57). A member class `Outer$Inner$Val` (simple name `Inner$Val`) is rejected by `!n[k + 1..].contains("$")`.
  4. `dots()` replaces every `$` with `.`, turning a reference to top-level `p/Foo$Bar` (or member `p/Outer$Inner$Val`) into `p.Foo.Bar` (or `p.Outer.Inner.Val`).
- **Minimal fix:** Retain `outer_class_info_index` and `inner_name_index` in `ClassFile.read` to identify direct member classes and their exact simple names; as a minimal first step, align `top_class` with `binary_key` for leading `$`.

### B5 — `abstract` modifier illegally emitted on `enum` declarations (Medium)

- **Location:** `engine/idx/jar.blood:695` (compare with guards on lines 696-697).
- **Spec:** JLS §8.9, §8.9.1 (an `enum` declaration cannot be `abstract`, even though its classfile has `ACC_ABSTRACT` (`0x0400`) when an enum constant body implements an abstract method).
- **Details:** Lines 696-697 guard `final` and `sealed` with `&& !en`, but line 695 only checks `if c.flags & 0x400 != 0 && !iface { o.push("abstract ") }`.
- **Concrete failure scenario:** Any compiled enum with constant-specific class bodies and an abstract method (e.g., `enum Op { PLUS { int apply() { return 1; } }; abstract int apply(); }`) is printed as `public abstract enum Op {`, which is illegal Java syntax.
- **Minimal fix:** Change line 695 to `if c.flags & 0x400 != 0 && !iface && !en { o.push("abstract ") }`.

### B6 — Hardcoded 330-byte local-header read truncates long ZIP entries (Medium)

- **Location:** `engine/idx/jdk.blood:310, 326, 343-344`.
- **Spec:** ZIP file format (local file header length is `30 + file_name_length + extra_field_length`, where both lengths are `u16`).
- **Details:** `JdkLayer.load_all` sets `head = 30 + 300` for non-image archives (`ct.sym` and `.jmod`). If `file_name_length + extra_field_length > 300`, the initial read does not cover the full compressed payload (especially in non-`whole` mode, or for the last entry in `whole` mode). `entry_bytes` then hits `from + csize > b.len` (line 344) and silently returns `[]`. By contrast, `Jar.bytes` (`engine/idx/jar.blood:264-266`) reads the 30-byte header first to compute the exact payload offset.
- **Concrete failure scenario:** A `ct.sym` entry (which prepends `RELEASES/MODULE/` to the class path) or `.jmod` entry whose name + extra field exceeds 300 bytes produces empty bytes and a missing/empty stub.
- **Minimal fix:** When `!l.image && at + 30 <= b.len && from + csize > b.len`, fall back to reading the exact `csize` bytes from `e.off + 30 + le16(b, at + 26) + le16(b, at + 28)` via `fd`.

### B7 — `Workspace.patch_sources` omits `own_java` (Medium)

- **Location:** `engine/idx/shelf.blood:148-162` (compare with `Workspace.put_sources` at `engine/idx/shelf.blood:143`).
- **Details:** `put_sources` calls `ws.w.own_java(ids)` so top-level classes declared in workspace sources remove same-keyed entries from `ws.w.jar_classes`. `patch_sources` re-parses edited files and calls `ws.w.unlink()`, but never calls `ws.w.own_java`.
- **Concrete failure scenario:** When an older build of the same library is on the classpath and a developer edits an existing source file to declare a new top-level class `Foo` that also exists in that JAR, `ws.w.jar_classes` retains the JAR's `Foo` entry.
- **Minimal fix:** Collect the patched file IDs and call `ws.w.own_java(ids)` before `ws.w.unlink()`.

### B8 — Empty `j.bytes(m)` entries suppress `private static class` shadowing stub (Low-Medium)

- **Location:** `engine/idx/jar.blood:302` and `352`.
- **Details:** `Jar.unit` pushes `(m.clone(), b)` into `out` unconditionally even when `j.bytes(m)` returns `[]` (e.g., missing/stripped class file for a private nested supertype). In `print_class` (line 352), `has_class(unit, k)` then returns `true`, the recursive `print_class` fails `ClassFile.read([])`, and nothing is emitted—not even the fallback `private static class Name {}` placeholder meant to shadow supertype members of the same name.
- **Minimal fix:** Only push `(m.clone(), b)` in `Jar.unit` when `b.len() > 0` (or check `u.1.len() > 0` in `has_class`).

### B9 — `InnerClasses` does not verify `outer_class_info_index` or `inner_name_index` (Low)

- **Location:** `engine/idx/jar.blood:410-416`.
- **Spec:** JVMS §4.7.6 (`outer_class_info_index` is `0` for top-level/local/anonymous classes; `inner_name_index` is `0` for anonymous classes).
- **Details:** Lines 410-411 discard both indices, so `c.inner`/`c.hid` relies solely on `nested_in()` matching `$` and a byte `> '9'`.
- **Concrete failure scenario:** Non-javac or obfuscated bytecode with a local/anonymous class not prefixed by a digit, or an `InnerClasses` entry naming a class with a different enclosing class, can be misclassified as a named member class.
- **Minimal fix:** Only record `nm2` in `c.inner`/`c.hid` when `outer_class_info_index == me_idx` and `inner_name_index != 0`.

### B10 — `Mem.set_const` ignores `ACC_STATIC` and tag/descriptor compatibility (Low)

- **Location:** `engine/idx/jar.blood:478-493`.
- **Spec:** JVMS §4.7.2 and Table 4.7.2-A (`ConstantValue` must be ignored if the field is not `ACC_STATIC`; each descriptor kind allows only its matching constant-pool tag).
- **Details:** `set_const` neither checks `m.flags & 8 != 0` nor validates that `tag` matches `m.desc` (e.g., tag 3 for `B/C/I/S/Z`, tag 4 for `F`, tag 5 for `J`, tag 6 for `D`, tag 8 for `Ljava/lang/String;`). For a malformed classfile with tag 3 on a `Ljava/lang/String;` field, `m.konst` becomes `'L'` (maps to `.Unknown` downstream in `engine/sem/java_attr.blood:1564`), and tag 8 on a primitive field sets `m.konst = 's'`.
- **Minimal fix:** Return early if `m.flags & 8 == 0` or if `(tag, m.desc)` does not match JVMS Table 4.7.2-A.

### B11 — `zip_directory_at` breaks early on false `PK\x05\x06` in ZIP comment (Low)

- **Location:** `engine/idx/jar.blood:113-126`.
- **Spec:** ZIP End of Central Directory record scanning.
- **Details:** If a ZIP comment happens to contain the 4 bytes `0x06054b50` with `off + len > size`, line 122 executes `break` instead of continuing the backward scan (and aborts before trying the `65557`-byte window if encountered in the `4096`-byte window).
- **Minimal fix:** Continue scanning backward within `tail` when `off + len > size` (or when `off` does not start with `0x02014b50`), and `continue` to the `65557` window if no valid EOCD is found in `4096` bytes.

### B12 — `members()` inner attribute loop omits `r.bad` check (Low)

- **Location:** `engine/idx/jar.blood:462-471`.
- **Details:** Unlike `ClassFile.read` (line 386), `members()` does not check `if r.bad { return out }` inside `for _j in 0..na`. A truncated/corrupt classfile with a large `attributes_count` loops up to 65,535 times performing no-op reads.
- **Minimal fix:** Add `if r.bad { return out }` at the start of `for _j in 0..na`.

### B13 — `Record` component attribute skip does not bound `r.i += l` against `end` (Low)

- **Location:** `engine/idx/jar.blood:402`.
- **Spec:** JVMS §4.7.30 (`Record` attribute).
- **Details:** Inside the `record_component_info` attributes loop, `r.i += l` is not checked against `end`. A malformed `attribute_length` skips past the end of the `Record` attribute (caught only on the next `r.u2()`, or silently masked if it is the last component and last attribute because line 420 resets `r.i = end`).
- **Minimal fix:** Check `if r.i + l > end { return .None }` before `r.i += l`.

### B14 — `system-modules` line split does not strip `\r` (Low)

- **Location:** `engine/idx/jdk.blood:225`.
- **Details:** `split("\n")` leaves trailing `\r` characters if `system-modules` uses CRLF endings, causing `is_listed` exact matching (`v.contains(name)`) to fail for every module.
- **Minimal fix:** Trim whitespace / `\r` from each element of `listed` (and skip empty strings).

### B15 — `Jar.of_files` missing duplicate-key guard before pushing to `tops` (Low)

- **Location:** `engine/idx/jar.blood:83-87`.
- **Details:** Unlike `Jar.open_uncached` (line 73), `Jar.of_files` does not check `j.dir.len() > at` before pushing `(k, at.to_u32())` to `j.tops`. If called with duplicate names, `j.tops` gets a duplicate entry pointing at the next key's slot (or out of bounds if last). `class_files` normally yields unique paths, so this is latent.
- **Minimal fix:** Guard with `if j.dir.len() > at && top_class(std.bytes.of_str(n)) is .Some(k)`.

### B16 — `file_mark` hashes directory entries in `Fs.list` order (Low)

- **Location:** `engine/idx/shelf.blood:36-46`.
- **Details:** `h = std.hash.wyhash(..., h)` chains hashes sequentially in the order yielded by `std.sys.Fs.list(d)`. If `Fs.list` returns filesystem (`readdir`) order rather than sorted order, an unchanged directory can produce different marks across calls, triggering spurious reopens in `JarShelf.hold`.
- **Minimal fix:** Sort directory entries before hashing, or combine per-entry hashes with an order-independent operation (XOR/wrapping sum).

### B17 — `load_kept` only prefetches supertypes of `facts[0]` (Low)

- **Location:** `engine/idx/shelf.blood:193-197` (and `engine/idx/class_facts.blood:160`; also `engine/java_session.blood:59, 65`).
- **Details:** `ClassFacts.above()` only returns `t.facts[0]`'s superclass and interfaces (the top-level class). Supertypes referenced only by nested classes in the same compilation unit are not prefetched during the same `load_kept` loop.
- **Minimal fix:** If callers expect the full supertype closure of nested classes in a single `load_kept` call, iterate all class-kind entries in `c.facts` instead of only `facts[0]`.

---

## Notable Design Gaps (Out of Scope / Not Parsing Bugs)

- **`EnclosingMethod` (JVMS §4.7.7):** Not parsed in `ClassFile.read`. Benign for javac-compiled code because local/anonymous classes carry `$<digit>` names filtered out by `nested_in`. Relevant only for non-javac/obfuscated classfiles.
- **`Record` printing & component metadata (`engine/idx/jar.blood:394-404, 680-778`):** Records are printed as `public final class ... extends java.lang.Record` rather than `record Foo(...)`. `ClassFacts.parts` stores erased `(name, descriptor)` without component annotations or generic signatures (and is not currently read anywhere in `engine/`).
- **`AnnotationDefault`:** Not parsed, so `@interface` stubs omit `default <value>` clauses on optional annotation elements.
- **`ClassFile.read` `mark_of` descriptors (`engine/idx/jar.blood:521-526`):** Line 522 matches `"Ljdk/internal/PreviewFeature+Annotation;"` (without `javac/`) while line 524 matches `"Ljdk/internal/javac/Restricted+Annotation;"` (with `javac/`). Left as an observation without asserting JDK-internal `ct.sym` naming.
- **`JdkLayer.fill` tie-breaking (`engine/idx/jdk.blood:276`):** Sorts `all` only by class name `a.1`, not `(a.1, a.0)`. Benign under JPMS (no split packages across resolved modules), but order-dependent if two resolved modules ever share a class name.
- **`Workspace.add_jar` vs `Workspace.for_shelf` JDK precedence:** `engine/api.blood:1861-1862` (non-`java_sig` path) lets `.jmod` / `lib/modules` overwrite classpath classes class-by-class without `jdk_shut`, whereas `Workspace.for_shelf` (`engine/idx/shelf.blood:126`) uses `World.offer_jdk` (package-level `l.open`/`l.shut` rules).
- **Other ZIP/JImage edge cases:** `Image.open` (`engine/idx/jar.blood:177`) assumes little-endian host order (commented on line 176); empty offset slots (`0`) in JImage add a harmless `""` entry to `m.mods` (skipped by `ext != "class"`); `zip_directory_at` does not parse ZIP64 locators/extra fields; `utf()` (`engine/idx/jar.blood:445`) uses `from_utf8_lossy` on Modified UTF-8 (supplementary characters in identifiers become `U+FFFD`, whereas `ConstantValue` strings preserve raw MUTF-8 bytes for `ja_from_mutf8`).

---

## False Alarms Checked

1. **`$$` in string literals (`jar.blood:326, 595`, `jdk_tests.blood:178, 351`, `jar_tests.blood:4`):** In Blood, `$$` is the escape for a single literal `$` inside interpolated strings, not a double-dollar bug. Verified by tests (`jar_tests.blood:4`, `jdk_tests.blood:356`).
2. **Enum constructor synthetic `(String, int)` parameters (`jar.blood:746, 755`):** Although the comment mentions enum constructors and line 755 only strips `needs_outer`, Java enum constructors are implicitly `private` (JLS §8.9.2), so `m.flags & 0x1002 != 0` at line 741 skips them anyway. (Only non-javac bytecode with non-private enum constructors would hit this.)
3. **Class-level `JF_ANNOTATED` not set (`jar.blood:392` vs `467`):** `class_facts.blood:26` motivates `JF_ANNOTATED` for bridge methods; `members()` sets it for all six `Runtime{Visible,Invisible}{,Parameter,Type}Annotations` attributes.
4. **`ModuleFile.read` following non-`transitive` `requires` (`jdk.blood:135, 172`):** Per JEP 261, module resolution from root modules follows all `requires` directives (not only `requires transitive`), and the unnamed module reads every resolved module.
5. **`default_modules` `release < 11` guard (`jdk.blood:164`):** Matches JEP 261 behavior for JDK 9/10 (`java.se` excludes Java EE and `java.smartcardio`) vs JDK 11+ (each observable non-incubator module exporting an unqualified package is a root).
6. **ASCII ordering of `$` in `JdkLayer.read` (`jdk.blood:378-384`):** `'$'` (36) sorts before `'-'` (45), `'.'` (46), `'/'` (47), `'0'` (48), `'A'` (65), `'_'` (95), and `'a'` (97), so `Outer$*` entries immediately follow `Outer`.
7. **`JdkLayer.fill` `last` update placement (`jdk.blood:279-281`):** `last` is assigned *after* `let mod = of.lookup_str(e.0) ?? continue`, so an unresolved module's class cannot shadow a resolved module's class with the same name.
8. **`JdkLayer.encode`/`decode` `JdkEnt` byte width (`jdk.blood:440, 462`):** `4 + 4 + 4 + 4 + 8 + 4 + 4 + 8 = 40`, matching `r.count(40)`.
9. **`ClassFact.number()` sign extension (`class_facts.blood:174-177`):** `I`, `B`, `S`, `Z` sign-extend bit 31; `C` fits in `0..65535`; `F`, `J`, `D` retain raw bits. Matches `engine/sem/java_attr.blood:1555-1565`.
10. **`pool()` constant-pool tag sizes & slot counts (`jar.blood:426-439`):** All 16 JVMS §4.4 Table 4.4-A tags have exact lengths, `Long` (5) and `Double` (6) advance `k` by 2, and `at[k]` points right after the tag byte (matching `utf()` and `const_int()`).
11. **`AnnoSays.read` tag peek reset (`jar.blood:560-573`):** On a non-matching tag byte, `r.i = from` restores the reader position cleanly before `element()` skips the value.
12. **`@Target({})` vs omitted `@Target` (`jar.blood:550, 565`, `engine/sem/java_anno.blood:172`):** Omitted `@Target` preserves `AT_NONE_SAID` (`any = true`); empty `@Target({})` sets `s.targets = 0` (`any = false`), matching JLS §9.6.4.1.
13. **`JF_POLY` signature-polymorphic predicate (`jar.blood:738, 759`):** Checks `MethodHandle`/`VarHandle`, `ACC_NATIVE | ACC_VARARGS` (`0x180`), and `m.desc.starts_with("([Ljava/lang/Object;)")`, matching JLS §15.12.3.
14. **`sig_params` `java.lang.Object` bound elision (`jar.blood:658`):** Preserves `java.lang.Object` only when it is the first bound followed by another bound (`:`), and elides it otherwise, matching JLS §4.6 / JVMS §4.7.9.1.
15. **`non-sealed` not printed (`jar.blood:685-714`):** Classfiles have no `ACC_NON_SEALED` flag; emitting `non-sealed` requires inspecting supertypes for `PermittedSubclasses`, outside single-classfile printing.
16. **`Mem.set_const` `at[i] + 4 > b.len` for `CONSTANT_String` (`jar.blood:479`):** Valid classfiles always contain fields/methods/attributes after the constant pool, so at least 4 bytes remain after any constant-pool entry.
17. **`.jmod` offset `+ base` (`jar.blood:57, 69, 121`):** Standard `.jmod` files prepend a 4-byte header before a ZIP whose offsets are relative to byte 4, so adding `base = 4` is correct.
18. **Data-descriptor ZIP entries (`jar.blood:69`, `jdk.blood:84`):** `csize`, `size`, `method`, and `off` come from the central directory, which is authoritative even when flag bit 3 is set.
19. **`JdkLayer.load_all` / `entry_bytes` short-read safety (`jdk.blood:323-344`):** Bounds checks on `at + 30`, `at + n`, and `from + csize` return `[]` without panicking on short/failed reads.
20. **`Jar.dir` insertion-order indexing (`jar.blood:70-73, 277, 285`):** `j.dir` never calls `remove`, and `jar_tests.blood:7-8` plus `jar_cache_tests.blood:89-93` confirm Blood's `Map` preserves insertion order across fresh and cached `Jar` instances.
21. **Duplicate entry precedence within one JAR (`jar.blood:71-73`):** Replacing in `j.dir` without pushing a second `tops` entry keeps `tops` pointing at the single `j.dir` slot so the last central directory entry wins consistently.
22. **`JarShelf.hold` caching missing paths as `b"none"` (`shelf.blood:30-31, 59`):** Intentional; avoids repeated failed resolves and automatically reopens once the file appears.
23. **`JarShelf.shrink` sparing `j.used == s.now` and `j.bytes == 0` (`shelf.blood:86-93`):** Matches its documented contract ("none of the last `hold`").
