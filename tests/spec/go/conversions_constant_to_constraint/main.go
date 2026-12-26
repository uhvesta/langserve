// A constant converts to a type parameter only when it does to each of its types.
package p

func _[T []int, U ~float64 | chan int, V ~float64 | ~int, W []byte | string]() {
	_ = T(1) // ERROR cannot convert
	_ = U(2) // ERROR cannot convert
	_ = V(3)
	_ = W("a")
	_ = W(65) // ERROR cannot convert
}
