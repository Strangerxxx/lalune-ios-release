#!/usr/bin/env python3
import plistlib
import subprocess
import sys

APP_GROUP = "com.apple.security.application-groups"

BUNDLE_ENTITLEMENTS = {
    "dev.lalune.lalune": {APP_GROUP: ["group.dev.lalune"]},
    "dev.lalune.lalune.tunnel": {APP_GROUP: ["group.dev.lalune"]},
}


def read_profile(path):
    decoded = subprocess.run(["security", "cms", "-D", "-i", path], stdout=subprocess.PIPE, check=True).stdout
    return plistlib.loads(decoded)


def matches(pattern, value):
    if pattern.endswith("*"):
        return value.startswith(pattern[:-1])
    return pattern == value


def permits(allowed, wanted):
    if isinstance(wanted, bool):
        return allowed is wanted
    if isinstance(wanted, list):
        return isinstance(allowed, list) and all(any(matches(p, w) for p in allowed) for w in wanted)
    return isinstance(allowed, str) and matches(allowed, wanted)


def entitlements_for(profile, bundle_id):
    app_id = f"{profile['ApplicationIdentifierPrefix'][0]}.{bundle_id}"
    return {
        "application-identifier": app_id,
        "com.apple.developer.team-identifier": profile["TeamIdentifier"][0],
        "com.apple.developer.networking.networkextension": ["packet-tunnel-provider"],
        "keychain-access-groups": [app_id],
        "get-task-allow": False,
        "beta-reports-active": True,
        **BUNDLE_ENTITLEMENTS[bundle_id],
    }


def main():
    if len(sys.argv) != 4:
        sys.exit(f"Usage: {sys.argv[0]} <profile.mobileprovision> <bundle id> <output.entitlements>")
    profile_path, bundle_id, output = sys.argv[1:]
    if bundle_id not in BUNDLE_ENTITLEMENTS:
        sys.exit(f"No entitlements defined for bundle ID {bundle_id}; expected one of {', '.join(BUNDLE_ENTITLEMENTS)}")
    profile = read_profile(profile_path)
    allowed = profile["Entitlements"]
    wanted = entitlements_for(profile, bundle_id)

    refused = [key for key, value in wanted.items() if not permits(allowed.get(key), value)]
    for key in refused:
        print(
            f"{profile_path}: {key} = {wanted[key]!r} is not allowed (profile has {allowed.get(key)!r})",
            file=sys.stderr,
        )
    if refused:
        sys.exit(1)

    with open(output, "wb") as file:
        plistlib.dump(wanted, file)
    print(f"Entitlements for {bundle_id} from profile '{profile['Name']}': {', '.join(wanted)}")


if __name__ == "__main__":
    main()
