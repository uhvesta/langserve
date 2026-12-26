// Select statements: cases must be sends or receives; receive forms may declare or assign.
package p

func use(a chan int, b <-chan string, c chan<- bool) {
	var i int
	var ok bool
	var m map[int]int
	select {
	case i, ok = <-a:
		_, _ = i, ok
	case m[0] = <-a:
	case v, more := <-b:
		_ = v
		//  ^ type: string
		_ = more
		//  ^ type: bool
	case c <- true:
	case (<-a):
	default:
	}
	select {
	case i = <-b: // ERROR string is not int
	case <-c: // ERROR receive from send-only
	case b <- "": // ERROR send to receive-only
	}
	select {
	case i++: // ERROR not a send or receive
	}
}
