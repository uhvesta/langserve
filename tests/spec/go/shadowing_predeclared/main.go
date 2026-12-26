// Predeclared identifiers: they can be redeclared and then mean something else.
package p

type byte = string

var a byte = "s"

func true_() {
	true := false
	var v bool = true
	_ = v
}

func b() {
	nil := 1
	var p *int = nil // ERROR nil is an int here
	_ = p
}

func c() {
	len := func(string) string { return "" }
	var n int = len("x") // ERROR string is not int
	_ = n
	s := len("y")
	_ = s
	//  ^ type: string
}

func d() {
	iota := 10
	const k = iota // ERROR iota is a variable here
}

func e() {
	const iota = 7
	const (
		p = iota
		q
	)
	var arr [p + q]int = [14]int{}
	_ = arr
}

type error interface{ Code() int }

func f(err error) {
	n := err.Code()
	_ = n
	//  ^ type: int
	_ = err.Error() // ERROR no method Error
}
