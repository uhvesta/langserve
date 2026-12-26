// The methods of a generic type take part in instantiation cycles.
package p

type List[P any] struct{} // ERROR instantiation cycle

func (List[Q]) wrap() (l List[List[Q]]) { return }
