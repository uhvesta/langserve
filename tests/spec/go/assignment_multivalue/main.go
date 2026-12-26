// Assignment statements: count and single-value rules.
package p

func two() (int, string) { return 1, "a" }
func none()              {}

var m map[string]int
var ch chan int

func use() {
	a, b := two()
	_, _ = a, b
	c := two() // ERROR two values for one variable
	_ = c
	d, e, f := two() // ERROR two values for three variables
	_, _, _ = d, e, f
	g, ok := m["x"]
	h, ok2 := <-ch
	_, _, _, _ = g, ok, h, ok2
	//              ^ type: bool
	v := none() // ERROR no value
	_ = v
	i, j := 1 // ERROR one value for two variables
	_, _ = i, j
	k, l := two(), 1 // ERROR multi-value in list
	_, _ = k, l
	_ = two() // ERROR two values
}
