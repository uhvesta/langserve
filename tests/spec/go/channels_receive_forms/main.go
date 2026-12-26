// Receive operator: value, comma-ok, and the direction required.
package p

type C <-chan string

func use(c C, s chan<- int, n int) {
	v := <-c
	_ = v
	//  ^ type: string
	x, ok := <-c
	_, _ = x, ok
	//        ^ def: 10
	var y, z = <-c
	_ = y
	//  ^ type: string
	_ = z
	//  ^ type: bool
	_ = <-s // ERROR receive from send-only
	_ = <-n // ERROR receive from non-channel
	a, b, d := <-c // ERROR too many variables
	_, _, _ = a, b, d
}
