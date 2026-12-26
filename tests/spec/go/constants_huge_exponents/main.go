// Constants beyond what the compiler represents.
package p

const big = 1e1000000000 // ERROR excessively large constant
const ok = 1e300 * 1e300 / 1e300
