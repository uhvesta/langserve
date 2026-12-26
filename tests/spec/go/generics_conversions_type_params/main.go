// Conversions: allowed when every type in the set converts; constants become non-constant.
package p

type Int interface{ ~int | ~int64 }

func A[T Int](x int) T        { return T(x) }
func B[T Int](x T) float64    { return float64(x) }
func C[T ~int8](x int) T      { return T(100) }
func D[T ~int8]() T           { return T(1000) } // ERROR cannot convert 1000
func E[T ~string | ~[]byte](x T) string { return string(x) }
func F[T Int, U ~float32](x T) U { return U(x) }
func G[T ~int](x T) int       { return x } // ERROR T is not int
func H[T ~[]int](x T) []int   { return x }
func I[T ~[]int](x []int) T   { return x }
func J[T ~int](x int) T       { return x } // ERROR int is not T
func K[T ~int | ~string](x T) int { return int(x) } // ERROR string to int
func L[T any](x T) any        { return x }
func M[T any](x any) T        { return x.(T) }
func N[T any](x any) T        { return x } // ERROR any is not T
func O[T ~int]() {
	const c = T(1) // ERROR T(1) is not constant
}
