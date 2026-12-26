// Terminating statements: a for without condition, range or a break that refers to it.
package p

func a() int {
	for {
	}
}

func b() int {
	for {
		switch {
		default:
			break
		}
		select {
		default:
			break
		}
		for {
			break
		}
	}
}

func c() int {
L:
	for {
		switch {
		default:
			break L
		}
	}
} // ERROR missing return

func d() int {
	for {
		if true {
			break
		}
	}
} // ERROR missing return

func e() int {
	for true {
	}
} // ERROR missing return

func f() int {
	for range 10 {
	}
} // ERROR missing return

func g() int {
	for ;; {
		func() {
			for {
				break
			}
		}()
	}
}

func h(c chan int) int {
	for {
		select {
		case <-c:
			continue
		}
	}
}
