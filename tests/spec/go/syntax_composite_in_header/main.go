// Composite literals: in if, for and switch headers it needs parentheses or brackets.
package p

type T struct{ a int }

func use(x T) {
	if x == (T{1}) {
	}
	for _, v := range []T{{1}} {
		_ = v
	}
	switch v := (T{2}); v {
	case T{2}:
	}
}
