package sample

default allow := false

allow if {
    input.method in {"GET", "HEAD", "OPTIONS"}
}

allow if {
    input.method in {"POST", "PUT", "PATCH", "DELETE"}
    "admin" in input.path
    "ADMIN_ROLE" in input.roles
}
