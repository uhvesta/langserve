package p

func f() {
	var x int
	var s uint
	x = (1 << s) << (1 << s)
	x = (1. << s) << (1 << s)  // ERROR shifted operand
	x = (1. << s) << (1. << s) // ERROR shifted operand
	_ = x
}
