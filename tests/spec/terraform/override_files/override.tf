variable "x" { default = "b" }
resource "terraform_data" "r" { count = 2 }
