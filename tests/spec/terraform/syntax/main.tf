locals {
  a = 1
  b =   # ERROR no value
  c = 3 4 # ERROR two values
}
output "a" { value = local.a }
output "b" { value = local.a # ERROR not closed on its line
}
