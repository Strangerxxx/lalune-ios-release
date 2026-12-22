# lalune-ios-release

Signs unsigned LaLune for iOS builds from Endlad2/LaLune and uploads them to TestFlight.

## Structure

- `.github/workflows/release.yml` — signs an Endlad2/LaLune tag build and uploads it to TestFlight
- `scripts/verify_run.sh` — checks that the build-apple.yml run built the tag it claims
- `scripts/check_build.sh` — checks bundle IDs and versions of the unsigned build
- `scripts/app_store_connect.py` — App Store Connect API requests with an ES256 token
- `scripts/fetch_profile.py` — downloads a provisioning profile by name from the App Store Connect API
- `scripts/entitlements.py` — writes each bundle's signing entitlements after checking the profile allows them
- `scripts/sign.sh` — signs the frameworks, the tunnel extension and the app with codesign
- `scripts/verify_signature.py` — verifies the signature and the signed entitlements of the app and the tunnel
- `CLAUDE.md` — instructions for Claude Code agents
- `README.md` — this file
