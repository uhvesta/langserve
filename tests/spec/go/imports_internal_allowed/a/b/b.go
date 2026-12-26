// b sits inside a, so it may import a/internal.
package b

import "example.com/c/a/internal/secret"

var V = secret.Value
