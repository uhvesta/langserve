// Package initialization: init takes nothing, returns nothing and cannot be referred to.
package p

func init() {}
func init() {}

func use() {
	init() // ERROR undefined init
	init := 1
	_ = init
}
