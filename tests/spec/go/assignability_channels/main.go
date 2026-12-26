// Assignability: a bidirectional channel goes to a directional one if a side is unnamed.
package p

type C chan int
type R <-chan int
type S chan<- int

var c C
var u chan int

var a <-chan int = c
var b R = u
var d S = u
var e R = c // ERROR both named
var f chan int = c
var g chan int = a // ERROR receive-only to bidirectional
var h <-chan float64 = u // ERROR element types differ
var i chan<- int = b // ERROR direction

func use() {
	x := <-a
	_ = x
	//  ^ type: int
	d <- 1
	<-d // ERROR receive from send-only
	a <- 1 // ERROR send to receive-only
	for range d { // ERROR range over send-only
	}
	close(d)
	close(a) // ERROR close receive-only
}
