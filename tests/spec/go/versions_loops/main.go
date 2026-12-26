// Ranges over integers and functions came with 1.22 and 1.23.
package p

func f(it func(yield func(int) bool)) {
	clear([]int{})
	for range 3 { // ERROR cannot range over 3
	}
	for range it { // ERROR cannot range over it
	}
}
