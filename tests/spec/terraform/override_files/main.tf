variable "x" {
  type    = string
  default = "a"
}
resource "terraform_data" "r" { input = var.x }
output "o" { value = null }
output "p" {} # ERROR an override does not stand in for a value
