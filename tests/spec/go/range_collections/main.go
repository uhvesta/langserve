// For statements with range clause: index and element types per range expression.
package p

type S string
type Arr [4]float32

func use(s S, p *Arr, m map[S][]int, r <-chan error, send chan<- int) {
	for i, c := range s {
		var a, b = i, c
		_ = a
		//  ^ type: int
		_ = b
		//  ^ type: rune
	}
	for _, f := range p {
		var x = f
		_ = x
		//  ^ type: float32
	}
	for k, v := range m {
		var x, y = k, v
		_ = x
		//  ^ type: S
		_ = y
		//  ^ type: []int
	}
	for e := range r {
		var x = e
		_ = x
		//  ^ type: error
	}
	for a, b := range r { // ERROR channel permits one variable
		_, _ = a, b
	}
	for range send { // ERROR send-only channel
	}
	var pm *map[int]int
	for range pm { // ERROR pointer to map
	}
	for range true { // ERROR cannot range over bool
	}
}
