#!/usr/bin/env python3
import sys

from app_store_connect import api

BUNDLE_ID = "dev.lalune.lalune"


def find_app_id():
    apps = api("GET", "/apps", {"filter[bundleId]": BUNDLE_ID})["data"]
    apps = [app for app in apps if app["attributes"]["bundleId"] == BUNDLE_ID]
    if len(apps) != 1:
        sys.exit(f"Expected one app with bundle ID {BUNDLE_ID}, found {len(apps)}")
    return apps[0]["id"]


def find_build_id(app_id, label, version, build_number):
    params = {
        "filter[app]": app_id,
        "filter[version]": build_number,
        "filter[preReleaseVersion.version]": version,
        "filter[preReleaseVersion.platform]": "IOS",
    }
    builds = api("GET", "/builds", params)["data"]
    if len(builds) != 1:
        sys.exit(f"Expected one build {label} in App Store Connect, found {len(builds)}")
    state = builds[0]["attributes"]["processingState"]
    if state != "VALID":
        sys.exit(f"Build {label} processing state is {state}, expected VALID")
    return builds[0]["id"]


def main():
    if len(sys.argv) != 3:
        sys.exit(f"Usage: {sys.argv[0]} <version> <build number>")
    version, build_number = sys.argv[1:]
    label = f"{version} ({build_number})"

    app_id = find_app_id()
    build_id = find_build_id(app_id, label, version, build_number)
    submissions = api("GET", "/betaAppReviewSubmissions", {"filter[build]": build_id})["data"]
    if not submissions:
        print(f"Beta App Review for {label}: not submitted")
        sys.exit(1)
    state = submissions[0]["attributes"]["betaReviewState"]
    print(f"Beta App Review for {label}: {state}")
    if state != "APPROVED":
        sys.exit(1)


if __name__ == "__main__":
    main()
