variable "x" {
  type    = string
  default = "a"
}
resource "terraform_data" "r" { input = var.x }
output "o" {}
