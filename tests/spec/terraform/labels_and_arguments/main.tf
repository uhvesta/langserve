variable {}                       # ERROR needs a name
resource "terraform_data" {}      # ERROR needs a type and a name
output "a" "b" { value = 1 }      # ERROR one label
locals "x" {}                     # ERROR no label
varible "x" {}                    # ERROR no such block
output "novalue" {}               # ERROR needs a value
module "nosource" {}              # ERROR needs a source
variable "source" {}              # ERROR reserved
resource "terraform_data" "1a" {} # ERROR not a name
variable "typo" {
  typ = string # ERROR no such argument
}
variable "checked" {
  type      = number
  sensitive = "maybe" # ERROR no bool
  validation {        # ERROR needs an error_message
    condition = var.checked > 1
  }
}
variable "never" {
  nullable = false
  default  = null # ERROR not with nullable = false
}
resource "terraform_data" "t" {
  inputs = 1 # ERROR no such argument
}
