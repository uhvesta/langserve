// Generic types: instantiation, receivers may rename or blank the type parameters.
package p

type Pair[K comparable, V any] struct {
	Key K
	Val V
}

func (p Pair[A, B]) Swapped() (B, A)   { return p.Val, p.Key }
func (p *Pair[K, _]) SetKey(k K)       { p.Key = k }
func (p Pair[K, V]) Self() Pair[K, V]  { return p }
func (p Pair[K]) Short()               {} // ERROR wrong number of type parameters

var bad Pair // ERROR generic type without instantiation
var few Pair[int] // ERROR not enough type arguments
var nc Pair[[]int, int] // ERROR slice is not comparable

func use() {
	var p Pair[string, int]
	v, k := p.Swapped()
	_ = v
	//  ^ type: int
	_ = k
	//  ^ type: string
	p.SetKey("a")
	p.SetKey(1) // ERROR int is not string
	q := p.Self().Self()
	_ = q
	//  ^ type: Pair[string, int]
	r := Pair[any, []Pair[int, bool]]{Key: 1}
	s := r.Val[0].Key
	_ = s
	//  ^ type: int
	var o Pair[string, float64] = p // ERROR different instantiations
	_ = o
}
