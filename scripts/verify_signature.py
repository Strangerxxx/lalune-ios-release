#!/usr/bin/env python3
import plistlib
import subprocess
import sys

NETWORK_EXTENSION = "com.apple.developer.networking.networkextension"
APP_GROUP = "com.apple.security.application-groups"


def signed_entitlements(bundle):
    output = subprocess.run(
        ["codesign", "-d", "--entitlements", "-", "--xml", bundle], stdout=subprocess.PIPE, check=True
    ).stdout
    return plistlib.loads(output) if output else {}


def main():
    if len(sys.argv) != 2:
        sys.exit(f"Usage: {sys.argv[0]} <LaLune.app>")
    app = sys.argv[1]
    tunnel = f"{app}/PlugIns/LaLuneTunnel.appex"

    if subprocess.run(["codesign", "--verify", "--deep", "--strict", "--verbose=2", app], check=False).returncode != 0:
        sys.exit(f"codesign --verify --deep --strict failed for {app}")

    app_entitlements = signed_entitlements(app)
    tunnel_entitlements = signed_entitlements(tunnel)
    problems = []
    for bundle, entitlements in ((app, app_entitlements), (tunnel, tunnel_entitlements)):
        if "packet-tunnel-provider" not in entitlements.get(NETWORK_EXTENSION, []):
            problems.append(f"{bundle}: signed {NETWORK_EXTENSION} does not contain packet-tunnel-provider")
    if "group.dev.lalune" not in app_entitlements.get(APP_GROUP, []):
        problems.append(f"{app}: signed {APP_GROUP} does not contain group.dev.lalune")
    if APP_GROUP in tunnel_entitlements:
        problems.append(f"{tunnel}: signed entitlements contain {APP_GROUP} = {tunnel_entitlements[APP_GROUP]!r}")
    if problems:
        sys.exit("\n".join(problems))
    print("Signed entitlements: the app has the network extension and the app group, the tunnel only the network extension")


if __name__ == "__main__":
    main()
