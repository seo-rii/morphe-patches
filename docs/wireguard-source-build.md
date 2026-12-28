# Building the unofficial WireGuard bundle from source

The v2.8.1 source is based on the official Morphe Patches `main` at
`99002f12e624a9003d5379faf25a22adb9d04aa1`, which includes the v2.8.0 release and
its published metadata. The app-local WireGuard implementation and localized
settings are included in the custom bundle.

Both native ABIs, Java/Kotlin extensions, and the Android patch DEX are built
from source. The build does not repair a previous release archive or modify
compiled Boolean literals. The final JVM and DEX defaults must both be true;
the in-app connection default remains false.

## Tools and fixed inputs

| Input | Required version |
| --- | --- |
| Gradle | Checked-in wrapper 9.9.4, pinned SHA-256 |
| Gradle JVM | JDK 21 used for maintenance verification; Java target remains 17 |
| Android platform / Build-Tools | 37.0 / 37.0.0 |
| Go | 1.26.10 |
| Android NDK | r28c, 28.2.13676358 |
| Native minimum API / ABIs | 26 / arm64-v8a, x86_64 |

Install the required SDK packages if absent and review the applicable license
prompts. Set your own `JAVA_HOME`, `ANDROID_HOME`, `WIREGUARD_GO_BIN` (if the
pinned Go is not on PATH), and optionally `ANDROID_NDK_HOME`. No machine-specific
configuration, SDK, signing key or credentials are included in the source ZIP.

```sh
sdkmanager --install 'platforms;android-37.0' 'build-tools;37.0.0' 'ndk;28.2.13676358'
```

The native script rejects a different Go version, NDK revision or API. It
verifies `go.sum` modules and uses `-mod=readonly`, `-trimpath`, no VCS stamp,
fixed linker flags, and 16 KiB-compatible ELF alignment. Gradle fixes its native
output directory to the exact files it packages, so an inherited comparison
output override cannot cause stale payload selection. No native binaries or Go
implementation vendor tree are required in the Git patch.

The source ZIP includes snapshots for these pinned upstream dependencies.

| Directory | Repository | Commit |
| --- | --- | --- |
| morphe-patches-gradle-plugin | MorpheApp/morphe-patches-gradle-plugin | bd6d385debf7d0f5870987483a9467dfdb5e176d |
| morphe-patches-library | MorpheApp/morphe-patches-library | b963fba952c289152c7a20825f2a991b73423960 |
| morphe-patcher | MorpheApp/morphe-patcher | b9720eab53db7363d446299af4f37131d8c556fa |
| ARSCLib | MorpheApp/ARSCLib | e016e76dcce891872da34a595b7ea27b524c1c91 |
| smali | MorpheApp/smali | a68ae1212f05b36b47c7dd6c2deac2afe55a0958 |
| libass-jni | MorpheApp/libass-jni | bf543d4df82aa36d99828823744689433b5c7ccc |
| quackjs-java | MorpheApp/quackjs-java | d2c86fc1142e7a8e144c3959d869492e91497f0b |

See `native/wireguard/go.mod`, `go.sum`, and `licenses/SOURCES.md` for the
native engine's dependency versions, checksums and sources.

The matching libass JNI archive contains the locked third-party sources,
licenses and relink materials for the native caption libraries bundled in the
MPP. [libass-jni 0.1.2 source archive](https://github.com/MorpheApp/libass-jni/releases/download/v0.1.2/libass-jni-0.1.2-source.tar.gz)

## Build and test with public dependencies

Gradle resolves the pinned versions from Maven Central, Google Maven, the
Gradle Plugin Portal and JitPack. The Go module service supplies dependencies
for the native engine on a fresh build. Gradle plugin 2.3.1 makes GitHub
Packages optional, so a GitHub token is unnecessary.

Run these commands from `morphe-wireguard/` within the extracted source ZIP or
from a checkout of the custom source branch. Use a checkout location with no
sibling `morphe-patcher` or `morphe-patches-library` directory so Gradle uses
the pinned public artifacts.

```sh
bash gradlew :patches:test :extensions:shared:library:testDebugUnitTest \
  :extensions:shared-youtube:library:testDebugUnitTest \
  :extensions:assistant:library:testDebugUnitTest :extensions:reddit:testDebugUnitTest \
  :extensions:youtube:testDebugUnitTest :extensions:music:testDebugUnitTest \
  :patches:checkStringResources --no-daemon
bash gradlew :patches:verifyWireGuardBundleLoading --no-daemon
```

The loader verification depends on `buildAndroid`, which now builds the native
libraries before resources are packaged. Run this archive task last: the
upstream Android task appends DEX to its JVM archive in place, so a later JVM
archive task can recreate it without DEX. `testDebugUnitTest` is the ordinary AGP
unit-test task; this configuration does not expose a release unit-test task.

## Obtain the corresponding dependency sources

The full source ZIP contains the main project and the seven pinned dependency
snapshots under `public-dependencies/`, with their licenses. From a
main-project-only checkout, fetch the same revisions into a new directory:

```sh
wireguard_sources=/path/to/new-public-sources
python3 scripts/prepare-wireguard-public-sources.py "$wireguard_sources"
```

The script requires a new destination directory and checks the exact revision
of each unmodified source checkout. It is unnecessary when building from the
full source ZIP. The Gradle init scripts in `build-support/` document historical
releases that used GitHub Packages.

## Final artifact checks

Use actual paths for the bundle and installed Android SDK/NDK:

```sh
wireguard_bundle=patches/build/libs/patches-2.8.1.mpp
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
python3 scripts/verify-wireguard-bundle.py "$wireguard_bundle" \
  --dexdump "$ANDROID_HOME/build-tools/37.0.0/dexdump"
python3 scripts/set-wireguard-defaults.py verify "$wireguard_bundle" \
  --dexdump "$ANDROID_HOME/build-tools/37.0.0/dexdump"

# Native tests use loopback peers and generated keys, not a personal provider.
(cd native/wireguard && "$WIREGUARD_GO_BIN" test -race -count=1 ./...)
(cd native/wireguard && "$WIREGUARD_GO_BIN" vet ./...)
WIREGUARD_JAVA_HOME="$JAVA_HOME" bash scripts/test-wireguard-jni.sh
```

For APK-level patching and Desktop validation, use
`scripts/validate-wireguard-apk.py --help`. It accepts original APKs and records
actual patch/SDK/validation results. A successful APK build/`--validate` does
not establish app launch, profile import, remote handshake, playback, DNS path,
network handoff, or complete app coverage.

Use the [device acceptance checklist](wireguard-device-acceptance.md) for
target-app testing. The custom release includes `RELEASE-SHA256SUMS.txt` with
the checksums of the published files.
