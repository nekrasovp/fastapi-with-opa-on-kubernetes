package sample

default allow := false

allow if {
    input.method != "POST"
}

allow if {
    input.method == "POST"
    "admin" in input.path
    "ADMIN_ROLE" in input.roles
}
