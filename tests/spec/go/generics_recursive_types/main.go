// Generic types: self-referencing instantiations and constraints that mention their parameter.
package p

type Node[T any] struct {
	left, right *Node[T]
	val         T
}

type Ordered[T any] interface{ Less(T) bool }

type Int int

func (a Int) Less(b Int) bool { return a < b }

type Tree[T Ordered[T]] struct{ root *Node[T] }

func (t *Tree[T]) Min() (z T) {
	for n := t.root; n != nil; n = n.left {
		z = n.val
	}
	return
}

type Adder[A Adder[A]] interface{ Add(A) A }

type V struct{}

func (V) Add(V) V { return V{} }

func Twice[A Adder[A]](a A) A { return a.Add(a) }

var t Tree[Int]
var u Tree[int] // ERROR int lacks Less

type Bad[T any] struct {
	f Bad[T] // ERROR invalid recursive type
}

type P[T any] T // ERROR cannot use type parameter as type

func use() {
	m := t.Min()
	_ = m
	//  ^ type: Int
	w := Twice(V{})
	_ = w
	//  ^ type: V
}
