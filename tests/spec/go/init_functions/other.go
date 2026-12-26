// init in the package block may only be a function.
package p

var init = 1 // ERROR cannot declare init

func init(x int) {} // ERROR init must have no arguments

type T struct{ init int }

func (T) main() {}
