# Java: where it stands

Branch `java`. Merge `main` into it often; it is merged back into `main` often.

## Layout
1. `engine/syn/java.blood`: symbols and scopes, for every file.
2. `engine/syn/java_tree.blood`: the full syntax tree; files it cannot read skip the deep checks.
3. `engine/idx/jar.blood`: class files, read as Java source.
4. `engine/sem/java.blood`: types, supertypes, inference (`java_binds`, four passes).
5. `engine/sem/java_over.blood`: which overload is meant.
6. `engine/sem/java_ex.blood`: conversions; each FITS, is a MISFIT, or is UNSURE.
7. `engine/sem/java_check.blood`: checks of expressions and statements; `java_deep` runs each member.
8. `engine/sem/java_flow.blood`: assignment, reachability, captures.
9. `engine/sem/java_throw.blood`, `java_cover.blood`: exceptions; whether a switch covers everything.

A type that is not known never leads to a report.

## Measured (development build)
- guava/src against javac: 158,105 of 158,106 definitions the same, none different. Variable types: 51,989 the same with type
  arguments, 278 different, 16 unknown.
- `tests/spec/java`: 300 of 616 errors, 1 false; types 78 of 95; definitions 20 of 24.
- guava 6 reports, all true; junit5 none.
- javac's own tests (an earlier build): 1,111 of 16,925 expected errors, 132 false reports in 31 files, 408 tests left out. Test
  libraries that are missing inflate the expected count.
- Speed: guava took 19 s on a machine under heavy load. The aim is 1.5 s.

The oracles are in `tests/parity/java/oracle` and `tests/parity/java/judge`; the commands are at the top of `compare.py` and `score.py`.

## Known to be wrong
- `?` is shown as its bound (`TypeVariable<?>`).
- `new Box<>(1)` shows `Box`, without its type argument.
- The type of `? :` and of a `switch` expression is often unknown.
- Fields of wildcards whose bound is an intersection.
- `\uXXXX` inside names.
- `java.util.List` where a member type `List` hides it: the one false report.

## Not done
- A method's own `throws X` stays unknown; error types are not in hover.
- Checks of whole classes (missing overrides, clashes, modifiers): not started.
- The Maven and Gradle adapters have never been run through `--mode build`; the Gradle Tooling API is not started.
- `java_tests.blood`, Lombok, the sources of openjdk itself.

## Next
1. The 278 types that differ.
2. The types of expressions: the oracle writes them (`A` records), nothing compares them yet.
3. The same comparison for junit5, then for other repositories.
4. Speed.
