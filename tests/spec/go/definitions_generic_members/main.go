// Selectors: members of instantiated generic types lead to the generic declaration.
package p

type Stack[T any] struct {
	items []T
}

func (s *Stack[T]) Push(v T) { s.items = append(s.items, v) }

type Named struct{ Stack[string] }

func use() {
	var n Named
	n.Push("a")
	//^ def: 8
	var i = n.items
	//        ^ def: 5
	_ = i
	//  ^ type: []string
	n.Stack.Push(1) // ERROR int is not string
	var s Stack[int]
	s.Push(1)
	//^ def: 8
	var p = s.Push
	_ = p
}
