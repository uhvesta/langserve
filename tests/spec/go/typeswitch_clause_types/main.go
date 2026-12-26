// Type switches: the symbol has the case type only in single-type clauses.
package p

import "io"

type MyErr struct{}

func (*MyErr) Error() string { return "" }

func use(x any) {
	switch v := x.(type) {
	case nil:
		_ = v
		//  ^ type: any
	case int:
		_ = v
		//  ^ type: int
	case []byte, string:
		_ = v
		//  ^ type: any
	case io.Reader:
		_ = v
		//  ^ type: io.Reader
	case error:
		_ = v
		//  ^ type: error
	case func(int) string:
		_ = v
		//  ^ type: func(int) string
	default:
		_ = v
		//  ^ type: any
		var w = v
		//      ^ def: 11
		_ = w
	}
	switch e := x.(error).(type) {
	case *MyErr:
		_ = e
		//  ^ type: *MyErr
	default:
		_ = e
		//  ^ type: error
	}
}
