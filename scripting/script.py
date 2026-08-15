import json
import sys


def check_plan(filename):
    with open(filename, "r", encoding="utf-8") as f:
        plan = json.load(f)

    resource_changes = plan.get("resource_changes", [])

    violations = []

    for resource in resource_changes:
        address = resource.get("address", "unknown")
        change = resource.get("change", {})
        actions = change.get("actions", [])

        # Rule 1:
        # Only create or modify are allowed.
        if not actions:
            violations.append(
                f"{address}: No valid action found"
            )
            continue

        if any(action not in {"create", "update"} for action in actions):
            violations.append(
                f"{address}: Invalid action {actions}. "
                f"Only create or modify/update actions are allowed."
            )
            continue

        # A pure create is allowed.
        if actions == ["create"]:
            continue

        # Terraform represents modification as "update".
        if actions == ["update"]:
            before = change.get("before") or {}
            after = change.get("after") or {}

            before_tags = before.get("tags") or {}
            after_tags = after.get("tags") or {}

            changed_attributes = set()

            all_keys = set(before.keys()) | set(after.keys())

            for key in all_keys:
                if before.get(key) != after.get(key):
                    changed_attributes.add(key)

            # Only tags are allowed to change.
            if changed_attributes != {"tags"}:
                violations.append(
                    f"{address}: Modified attributes "
                    f"{sorted(changed_attributes)}. "
                    f"Only tags.GitCommitHash may be modified."
                )
                continue

            # Determine which tags changed.
            tag_keys = set(before_tags.keys()) | set(after_tags.keys())

            changed_tags = {
                key
                for key in tag_keys
                if before_tags.get(key) != after_tags.get(key)
            }

            if changed_tags != {"GitCommitHash"}:
                violations.append(
                    f"{address}: Modified tags "
                    f"{sorted(changed_tags)}. "
                    f"Only GitCommitHash may be modified."
                )

    if violations:
        print("\n=== SECURITY GATE: FAILED ===\n")

        for violation in violations:
            print(f"[BLOCK] {violation}")

        print("\nAction: DO NOT RUN terraform apply.")
        return 1

    print("\n=== SECURITY GATE: PASSED ===")
    print("\nAll resource changes are allowed.")
    print("Action: terraform apply may proceed.")

    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage:")
        print("python script.py <tfplan.json>")
        sys.exit(2)

    sys.exit(check_plan(sys.argv[1]))