// Arithmetic and comparison: an operator must be valid for every type in the type set.
package p

type Number interface{ ~int | ~float64 }
type Ordered interface{ ~int | ~string }

func Sum[T Number](xs ...T) (s T) {
	for _, x := range xs {
		s += x
	}
	return
}

func Mod[T Number](a, b T) T { return a % b } // ERROR % not defined on float
func Less[T Ordered](a, b T) bool { return a < b }
func Neg[T Ordered](a T) T { return -a } // ERROR - not defined on string
func Add1[T Ordered](a T) T { return a + 1 } // ERROR 1 is not a string
func Eq[T any](a, b T) bool { return a == b } // ERROR any is not comparable
func Eq2[T comparable](a, b T) bool { return a == b }
func Lt[T comparable](a, b T) bool { return a < b } // ERROR not ordered
func Nil[T any](a T) bool { return a == nil } // ERROR mismatched with nil
func Cat[T ~string](a T) T { return a + "x" }
func Big[T ~int8 | ~int16](a T) T { return a + 1000 } // ERROR 1000 overflows int8
func Not[T ~bool](a T) T { return !a }
func Half[T Number](a T) T { return a / 2 }
func Frac[T Number](a T) T { return a * 0.5 } // ERROR 0.5 truncated for int
