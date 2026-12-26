// Alias declarations: generic aliases are identical to what they stand for.
package p

type Set[T comparable] = map[T]struct{}

type List[T any] []T
type L[T any] = List[T]
type IntList = List[int]

func (l List[T]) Len() int { return len(l) }

var s Set[string] = map[string]struct{}{}
var m map[string]struct{} = s
var a L[int] = IntList{}
var b List[string] = a // ERROR different instantiations
var c Set // ERROR generic alias without instantiation
var d Set[[]int] // ERROR slice not comparable

type Bad[P any] = P // ERROR alias to its own type parameter

func use() {
	n := a.Len()
	_ = n
	//  ^ type: int
	for k := range s {
		var x = k
		_ = x
		//  ^ type: string
	}
}

func (L[T]) Nope() {} // ERROR receiver is a generic alias
func (IntList) No() {} // ERROR alias denotes an instantiated type
