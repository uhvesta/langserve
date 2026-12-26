// Calls and variadic parameters: counts, spreading and multi-value arguments.
package p

func two() (int, int)                   { return 1, 2 }
func add(a, b int) int                  { return a + b }
func sum(xs ...int) int                 { return 0 }
func head(a int, xs ...int)             {}
func any_(xs ...any)                    {}

type Ints []int

var s []int
var named Ints

func use() {
	_ = add(two())
	_ = sum(two())
	head(two())
	any_(two())
	_ = sum(s...)
	_ = sum(named...)
	_ = sum(1, s...) // ERROR too many arguments
	head(1, s...)
	head(s...) // ERROR not enough arguments
	_ = add(1, two()) // ERROR multi-value in single context
	_ = sum(two(), 3) // ERROR multi-value in single context
	_ = add(1) // ERROR not enough
	_ = add(1, 2, 3) // ERROR too many
	_ = add(s...) // ERROR add is not variadic
	any_(s...) // ERROR []int is not []any
	any_(nil...)
	_ = sum([]any{}...) // ERROR []any is not []int
	sum := sum()
	_ = sum
	//  ^ type: int
}
