package sample_test

import data.sample.allow

test_get_is_allowed if {
    allow with input as {
        "method": "GET",
        "path": ["v1", "admin", "users", "alice"],
        "roles": [],
    }
}

test_admin_post_is_allowed if {
    allow with input as {
        "method": "POST",
        "path": ["v1", "admin", "users", "alice"],
        "roles": ["ADMIN_ROLE"],
    }
}

test_admin_delete_is_allowed if {
    allow with input as {
        "method": "DELETE",
        "path": ["v1", "admin", "users", "alice"],
        "roles": ["ADMIN_ROLE"],
    }
}

test_admin_post_without_role_is_denied if {
    not allow with input as {
        "method": "POST",
        "path": ["v1", "admin", "users", "alice"],
        "roles": [],
    }
}

test_non_admin_post_is_denied if {
    not allow with input as {
        "method": "POST",
        "path": ["v1", "public"],
        "roles": ["ADMIN_ROLE"],
    }
}

test_delete_without_role_is_denied if {
    not allow with input as {
        "method": "DELETE",
        "path": ["v1", "admin", "users", "alice"],
        "roles": [],
    }
}
