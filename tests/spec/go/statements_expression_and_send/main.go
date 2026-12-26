// Expression, send and IncDec statements.
package p

func f() (int, int) { return 0, 0 }

func use(c chan<- int, r <-chan int, n int) {
	f()
	(f())
	<-r
	(<-r)
	c <- 'a'
	c <- 1.5 // ERROR truncated
	r <- 1 // ERROR send to receive-only
	n <- 1 // ERROR send to non-channel
	n + 1 // ERROR unused expression
	n // ERROR unused expression
	int(n) // ERROR unused conversion
	"a" // ERROR unused literal
	var x struct{ a int }
	x.a++
	x.a // ERROR unused selector
	var f float32 = 1
	f--
	var z complex64
	z++
}
