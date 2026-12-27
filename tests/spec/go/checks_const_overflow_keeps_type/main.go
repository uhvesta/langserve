package p

type myint int

const ti0 int8 = 1
const ti2 int64 = 1
const ti3 myint = 1 << 100 // ERROR overflows

const ti12 = ti3 / ti0 // ERROR mismatched types
const ti15 = ti3 % ti0 // ERROR mismatched types
const ti16 = ti2 & ti3 // ERROR mismatched types
