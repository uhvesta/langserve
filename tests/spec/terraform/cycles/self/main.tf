locals {
  self = "x${local.self}" # ERROR defined by itself
}
