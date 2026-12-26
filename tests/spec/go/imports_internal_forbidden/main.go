// Internal packages: not importable from outside the parent directory.
package p

import "example.com/c/a/internal/secret" // ERROR use of internal package not allowed

var v = secret.Value
