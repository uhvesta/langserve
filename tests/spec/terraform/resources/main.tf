variable "n" { type = number }
variable "names" { type = list(string) }
resource "terraform_data" "one" {
  input = "a"
  lifecycle {
    create_before_destroy = true
    ignore_changes        = [input]
    precondition {
      condition     = var.n > 1
      error_message = "small"
    }
    postcondition {
      condition     = self.id != ""
      error_message = "empty"
    }
  }
  provisioner "local-exec" {
    when    = destroy
    command = "echo ${self.id}"
  }
}
resource "terraform_data" "counted" {
  count            = var.n
  input            = count.index
  triggers_replace = terraform_data.one.id
  #                                 ^ def: 3
}
resource "terraform_data" "keyed" {
  for_each = toset(var.names)
  input    = each.value
  #               ^ type: string
  depends_on = [terraform_data.counted]
}
resource "terraform_data" "listed" {
  for_each = var.names # ERROR a list
}
resource "terraform_data" "both" {
  count    = 1
  for_each = {} # ERROR not with count
}
resource "terraform_data" "bad" {
  input = self.id # ERROR no self here
}
locals {
  a = terraform_data.one.id
  b = terraform_data.one[0].id # ERROR there is one
  c = terraform_data.counted[0].id
  d = terraform_data.counted.id # ERROR a list
  e = terraform_data.counted.*.id
  f = terraform_data.keyed["a"].output
  g = terraform_data.keyed.id # ERROR a map
  h = terraform_data.one.idd  # ERROR no such attribute
  i = { for k, v in terraform_data.keyed : k => v.id }
}
moved {
  from = terraform_data.old
  to   = terraform_data.one
}
removed {
  from = terraform_data.gone
  lifecycle { destroy = false }
}
