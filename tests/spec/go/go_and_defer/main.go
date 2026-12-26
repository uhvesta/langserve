// Go and defer statements: the expression must be an unparenthesised call, restricted built-ins.
package p

type S struct{}

func (S) M() int { return 0 }

func use(c chan int, s []int) {
	var v S
	go v.M()
	defer v.M()
	go func() int { return 1 }()
	defer close(c)
	defer copy(s, s)
	defer recover()
	go panic(1)
	defer len(s) // ERROR len result unused
	go append(s, 1) // ERROR append result unused
	defer int(1) // ERROR conversion is not a call
	defer v.M // ERROR must be a call
	go (v.M()) // ERROR parenthesised
}
