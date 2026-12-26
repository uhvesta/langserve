// Expression switches: cases must be comparable to the tag, constants unique.
package p

type Color int

const (
	Red Color = iota
	Green
)

type I interface{ M() }
type T int

func (T) M() {}

func use(c Color, i I, n int, s []int, f func()) {
	switch c {
	case Red, Green:
	case 7:
	case n: // ERROR int against Color
	}
	switch c {
	case Red:
	case 0: // ERROR duplicate case
	}
	switch i {
	case T(1):
	case nil:
	case 1: // ERROR int against I
	}
	switch {
	case n: // ERROR non-boolean case
	case n > 0, n > 0:
	}
	switch s {
	case nil:
	case s: // ERROR slice only compares to nil
	}
	switch f {
	case nil:
	}
	switch x := n; x {
	case 1.5: // ERROR truncated
	case 'a', 'a': // ERROR duplicate case
	}
	switch nil { // ERROR nil tag
	}
	switch n {
	default:
	default: // ERROR multiple defaults
	}
	switch true {
	case n == 1:
	}
}
