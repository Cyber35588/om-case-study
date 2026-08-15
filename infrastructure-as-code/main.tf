

variable "files" {
  default = 5
}

resource "local_file" "foo" {
  for_each = toset(["0", "2", "3", "4"])

  content  = "# Some content for file ${each.key}"
  filename = "file${each.key}.txt"
}
moved {
  from = local_file.foo[0]
  to   = local_file.foo["0"]
}

moved {
  from = local_file.foo[2]
  to   = local_file.foo["2"]
}

moved {
  from = local_file.foo[3]
  to   = local_file.foo["3"]
}

moved {
  from = local_file.foo[4]
  to   = local_file.foo["4"]
}