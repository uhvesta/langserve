// Method sets: pointer-receiver methods belong to *T only, but calls on addressable T work.
package p

type C struct{ n int }

func (c *C) Inc()     { c.n++ }
func (c C) Get() int  { return c.n }

type Incer interface{ Inc() }
type Getter interface{ Get() int }

func mk() C { return C{} }

var m map[string]C

func use() {
	var c C
	c.Inc()
	var a Incer = &c
	var b Incer = c // ERROR Inc has pointer receiver
	var d Getter = c
	var e Getter = &c
	mk().Inc() // ERROR not addressable
	mk().Get()
	C{}.Inc() // ERROR not addressable
	(&C{}).Inc()
	m["x"].Inc() // ERROR not addressable
	_ = m["x"].Get()
	s := []C{c}
	s[0].Inc()
	arr := [1]C{}
	arr[0].Inc()
	_, _, _, _ = a, b, d, e
	var f = c.Inc
	//  ^ type: func()
	g := (*C).Get
	_ = g
	//  ^ type: func(*C) int
	_ = f
}
