//go:build patched

package x

import "runtime"

// Only for a Go toolchain that adds runtime.Goid.
func ID() int { return int(runtime.Goid()) }
