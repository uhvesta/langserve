variable "a" { type = strng }                    # ERROR no such type
variable "b" { type = "string" }                 # ERROR written without quotes
variable "c" { type = list(string, number) }     # ERROR one type
variable "d" { type = object }                   # ERROR needs its attributes
variable "e" { type = lst(string) }              # ERROR no such type
variable "f" { type = optional(string) }         # ERROR only in an object
variable "g" { type = object({ x = optional }) } # ERROR needs a type
variable "h" {
  type    = number
  default = "x" # ERROR no number
}
variable "i" {
  type    = list(string)
  default = { a = 1 } # ERROR an object
}
variable "j" {
  type    = object({ a = string, b = optional(number) })
  default = { b = 1 } # ERROR a is missing
}
variable "k" {
  type    = bool
  default = "yes" # ERROR no bool
}
variable "ok1" {
  type    = number
  default = "12"
}
variable "ok2" {
  type    = map(object({ n = number, s = optional(list(string), []) }))
  default = { a = { n = 1 }, b = { n = "2", s = ["x"] } }
}
variable "ok3" {
  type    = tuple([string, number])
  default = ["a", 1]
}
variable "ok4" {
  type    = set(string)
  default = ["a", 1, true]
}
variable "ok5" {
  type    = any
  default = null
}
variable "ref" { default = var.ok1 }   # ERROR only constants
variable "fn" { default = upper("a") } # ERROR only constants
