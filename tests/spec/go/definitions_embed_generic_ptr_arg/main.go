// Embedded generic structs instantiated with non-identifier type arguments.
package p

type entry[V any] struct{ val V }

type inner[V any] struct {
	limit int
	item  V
}

type outer[V any] struct {
	inner[*entry[V]]
	extra bool
}

type outerSlice[V any] struct {
	inner[[]V]
}

func (o *outer[V]) get() int {
	return o.limit
	//       ^ def: 7
	//       ^ type: int
}

func use[V any](o *outer[V], s *outerSlice[V]) (*entry[V], []V) {
	a := o.item
	//     ^ def: 8
	//     ^ type: *entry[V]
	b := s.item
	//     ^ def: 8
	//     ^ type: []V
	return a, b
}
