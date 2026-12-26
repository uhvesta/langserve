// Type inference: a generic function assigned, passed or returned where a function type is expected.
package p

func Neg[T int | float64](x T) T { return -x }
func Apply(f func(int) int, v int) int { return f(v) }
func GApply[T any](f func(T) T, v T) T { return f(v) }

type Op func(float64) float64

func pick() func(float64) float64 { return Neg }

func use() {
	var a func(int) int = Neg
	var b Op = Neg
	_ = Apply(Neg, 1)
	c := GApply(Neg, 2.5)
	_ = c
	//  ^ type: float64
	d := GApply(Neg[int], 1)
	_ = d
	//  ^ type: int
	var e func(string) string = Neg // ERROR string does not satisfy
	f := Neg // ERROR cannot infer
	_ = GApply(Neg, "") // ERROR string does not satisfy
	_, _, _, _ = a, b, e, f
}
