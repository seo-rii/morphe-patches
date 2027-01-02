# WireGuard v2.9.0 on Morphe Patches v2.9.0

The bundle uses the official [Morphe Patches v2.9.0 release](https://github.com/MorpheApp/morphe-patches/releases/tag/v2.9.0)
and its publication metadata at `f963c9168d3317f1974e01cea2abfb2917f3fbc3`.
The upstream catalogue adds recommended YouTube 21.40.166 and YouTube Music
9.40.51 targets, plus experimental YouTube 21.51.370 support.

The new upstream pronunciation dictionary downloader uses the shared
`Requester` to route through the configured proxy. It retains upstream
HTTP status handling, retries, and redirect checks. Morphe selects the two
proxy patches for each app by default. In-app routing requires opt-in.

## Build and static verification

- Gradle built the JVM and Android bundle from source at
  `d349093a15f00242e2a73945dd33816e32e33931` using the [pinned toolchain and inputs](wireguard-source-build.md).
- The patch JVM suite passed 88 tests with 14 skipped. Six extension suites
  passed 4,877 tests. The Python suite passed 46 tests.
- Go race tests, `go vet`, and 80 host JNI checks passed.
- Morphe verified 420,773 resource strings. The published catalogue retains the
  356 upstream patches and adds two WireGuard patches. The existing Network
  proxy patches are selected by default for YouTube and YouTube Music.
- The Morphe loader discovered all 358 patches. Static checks verified the
  Android DEX, both 64-bit ELF payloads and JNI exports, proxy routing calls,
  60 WireGuard strings in English and eight translations, and the JVM and DEX
  defaults.

## APK verification

- Morphe Desktop 2.10.0 ran `--validate` against the Google-signed YouTube
  Music 9.15.51 APK with both the WireGuard-focused selection and the normal
  defaults. Both outputs passed manifest, DEX, alignment, and native inspection.
  The focused output preserved all 21 original native libraries byte for byte.
- The compiled selector processed the Google-signed universal YouTube
  21.44.528 APK's four native ABI directories and selected exactly
  `arm64-v8a` and `x86_64` for WireGuard. This check exercised the selector
  on the original APK entries.

Full YouTube patching, app execution on Android, and live tunnel connectivity
remain unverified for this release.

The SHA-256 of `morphe-wireguard-youtube-music-preview-2.9.0.mpp` is
`9b6e397b0e02431c3832e078163d79e0da640628d8c126b97ea1081ad6519b99`.
