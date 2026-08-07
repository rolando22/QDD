# Mobile run recipes

These recipes are concrete but parameterized. Resolve every value from current
repository evidence; never substitute a memorized device name, UDID,
bundle/application id, script name, or path.

## Required values

| Placeholder | Resolve from |
| --- | --- |
| `<APP_REPO>` | argument, current Git root, or workspace configuration |
| `<APPLICATION_ID>` | iOS bundle id / Android `applicationId` in the native project configuration |
| `<SIM_TARGET>` | simulator/emulator name or id available on the machine and compatible with the repository's platform requirements |
| `<ENV_SCRIPT>` | the repository's own environment-switch script and its accepted targets |
| `<LAUNCHER_ALIAS>` | Android `AndroidManifest.xml` LAUNCHER intent-filter owner |

Stop when any value required for the requested run remains unresolved.

## Environment switching

1. Run `<ENV_SCRIPT> <TARGET>` from `<APP_REPO>` using only targets the script
   itself declares.
2. Re-read the repository's environment-mode state to confirm the switch took
   effect; do not trust the script's exit code alone.
3. Record the ACTIVE environment in every evidence record for the run. A run
   whose evidence does not state its environment is not attributable.

## Metro verification

Start Metro from `<APP_REPO>` with the repository's start script, then verify
the status endpoint before building:

```bash
curl -s http://localhost:8081/status
# expected: packager-status:running
```

A build that bundles from a stale or foreign Metro instance produces
unattributable behavior. If the port is already served, confirm the running
instance belongs to `<APP_REPO>` before reusing it.

## iOS boot, build, launch

1. Ensure JS dependencies match the lockfile first. Stale `node_modules`
   breaks `pod install` with version-resolution errors because native pods are
   resolved from the installed JS packages; reinstall JS dependencies with the
   repository's package manager before touching pods.
2. If the build fails with "sandbox is not in sync with the Podfile.lock",
   reinstall pods using the CocoaPods version pinned by the repository's
   `Gemfile`. If the bundler toolchain is unavailable, a global `pod` matching
   the pinned version is the acceptable substitute; an arbitrary version is
   not. Do not install new tooling from this capability.
3. Boot: `xcrun simctl boot "<SIM_TARGET>"` and open the Simulator app;
   confirm the device state is `Booted` before building.
4. Build and launch with the repository's run script (for example
   `npx react-native run-ios --simulator "<SIM_TARGET>"`).
5. Verify the app is foregrounded: take a screenshot or list the foreground
   app and confirm `<APPLICATION_ID>` is active. Build success plus install
   success is not launch proof.

## Android build, install, launch

1. Build and install with the repository's run script.
2. The launch step can fail with "Activity class does not exist" even after a
   successful install when the LAUNCHER intent-filter lives on an
   `<activity-alias>`: the RN CLI cannot resolve the main activity from an
   alias. Resolve `<LAUNCHER_ALIAS>` from the manifest and launch with the run
   script's `--main-activity <LAUNCHER_ALIAS>` option, or explicitly:

   ```bash
   adb -s <DEVICE_SERIAL> shell am start -n <APPLICATION_ID>/.<LAUNCHER_ALIAS>
   ```

3. Verify the app is foregrounded on the emulator/device before driving any
   scenario.

## Hop verification summary

| Hop | Proof required |
| --- | --- |
| Environment | re-read repository environment state after `<ENV_SCRIPT>` |
| Metro | status endpoint returns `packager-status:running` |
| Build | build command exits successfully with an emitted artifact |
| Install | install reported for `<APPLICATION_ID>` on `<SIM_TARGET>` |
| Launch | `<APPLICATION_ID>` observed foregrounded (screenshot/app state) |

"It compiled" is not "it runs". Mark cases dependent on a failed hop
`BLOCKED` with the failing boundary; do not continue as if the app were
running.
