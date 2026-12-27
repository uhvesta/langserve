// Valid Go repros for the 6 documented Q.go_fx gaps in engine/sem/effects.blood.
// (tests/errors/score.py does not yet have failure/effect markers.)
package p

import (
	"errors"
	"fmt"
	"io"
	"log"
)

var ErrBad = errors.New("bad input")

// GAP (Q.go_fx): reports error "wrap: %w", misses wrapped multi-token io.EOF.
func WrapsErr() error { return fmt.Errorf("wrap: %w", io.EOF) }

// GAP (Q.go_fx): reports joinError via Join(), misses ErrBad and io.EOF.
func JoinsErr() error { return errors.Join(ErrBad, io.EOF) }

func CallsGeneric[T any](x T) error {
	_ = x
	return ErrBad
}

// GAP (Q.go_fx): reports unknown (generic call closing ']' before '(' is skipped).
func CallsGenWrapper() error { return CallsGeneric[int](1) }

// GAP (Q.go_fx): still reports may panic despite deferred recover().
func DeferredRecover() {
	defer func() { _ = recover() }()
	panic("caught")
}

// GAP (Q.go_fx): reports no failures (all func literals are skipped).
func DeferredPanic() {
	defer func() { panic("later") }()
}

// GAP (Q.go_fx): reports no failures (log.Fatal* / os.Exit not tracked).
func LogFatalCall() { log.Fatal("bye") }
