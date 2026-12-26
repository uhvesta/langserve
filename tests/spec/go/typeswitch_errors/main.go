// Type switches: interface operand, possible cases, and no repeats.
package p

type S interface{ M() }
type T struct{}

func (*T) M() {}

type B = byte

func use(s S, x any, n int) {
	switch s.(type) {
	case *T:
	case T: // ERROR T does not implement S
	case int: // ERROR int does not implement S
	}
	switch n.(type) { // ERROR n is not an interface
	}
	switch x.(type) {
	case byte:
	case B: // ERROR duplicate case
	case nil:
	case nil: // ERROR multiple nil cases
	}
	switch x.(type) {
	case int, int: // ERROR duplicate case
	}
	switch v := 1; y := x.(type) {
	case int:
		_ = v + y
	}
}

func generic[P any](p P, x any) int {
	switch p.(type) { // ERROR type parameter operand
	}
	switch v := x.(type) {
	case P:
		var q P = v
		_ = q
		return 0
	case []P:
		return len(v)
	case int:
		return v
	}
	return 0
}
