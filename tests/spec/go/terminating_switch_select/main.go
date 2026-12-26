// Terminating statements: switch needs default and every clause terminating; select needs no default.
package p

func a(x int) int {
	switch x {
	case 1:
		fallthrough
	case 2:
		return 2
	default:
		panic(x)
	}
}

func b(x int) int {
	switch x {
	case 1:
		return 1
	}
} // ERROR no default

func c(x any) int {
	switch x.(type) {
	case int:
		return 1
	default:
		return 0
	}
}

func d(x int) int {
	switch {
	default:
		if x > 0 {
			break
		}
		return 1
	}
} // ERROR break refers to the switch

func e(ch chan int) int {
	select {
	case v := <-ch:
		return v
	case ch <- 1:
		return 1
	}
}

func f() int {
	select {}
}

func g(ch chan int) int {
	select {
	case <-ch:
		return 1
	default:
	}
} // ERROR default clause does not terminate

func h(x int) int {
	switch x {
	default:
		return 1
	case 1:
	}
} // ERROR empty clause
