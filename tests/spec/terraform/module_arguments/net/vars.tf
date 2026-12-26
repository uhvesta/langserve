variable "name" { type = string }
variable "sizes" { type = list(number) }
variable "tags" {
  type    = map(string)
  default = {}
}
variable "who" {
  type = object({
    name = string
    age  = optional(number, 3)
  })
  default = null
}
