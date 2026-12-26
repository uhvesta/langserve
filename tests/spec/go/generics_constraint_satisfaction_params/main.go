// Satisfying a type constraint: one type parameter's constraint must imply another's.
package p

type Num interface{ ~int | ~float64 }
type Int interface{ ~int }
type Str interface {
	~int
	String() string
}

func NeedNum[T Num](T) {}
func NeedInt[T Int](T) {}
func NeedStr[T interface{ String() string }](T) {}

func A[P Int](p P)  { NeedNum(p); NeedInt(p) }
func B[P Num](p P)  { NeedInt(p) } // ERROR float64 missing from ~int
func C[P Str](p P)  { NeedInt(p); NeedStr(p) }
func D[P Int](p P)  { NeedStr(p) } // ERROR missing String
func E[P any](p P)  { NeedNum(p) } // ERROR any
func F[P int](p P)  { NeedInt(p); NeedNum[P](p) }
func G[P Int](p P)  { NeedNum[int](p) } // ERROR P is not int
