from pathlib import Path

import yaml


ROOT = Path(__file__).parents[1]


def test_kubernetes_configmap_matches_tested_policy() -> None:
    policy = (ROOT / "policy/admin.rego").read_text().strip()
    configmap = yaml.safe_load((ROOT / "k8s/cm.yml").read_text())

    assert configmap["data"]["admin.rego"].strip() == policy


def test_kubernetes_app_uses_pod_local_opa() -> None:
    deployment = yaml.safe_load((ROOT / "k8s/deployment.yml").read_text())
    app_container = deployment["spec"]["template"]["spec"]["containers"][0]
    environment = {item["name"]: item["value"] for item in app_container["env"]}

    assert environment["OPA_SERVER_URL"].startswith("http://127.0.0.1:8181/")
    assert environment["OPA_HEALTH_URL"].startswith("http://127.0.0.1:8181/")
