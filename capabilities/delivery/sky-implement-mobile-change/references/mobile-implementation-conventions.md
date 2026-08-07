# Sky React Native implementation conventions

Every fact below is a knowledge-snapshot claim, not a live guarantee. Verify
each one in the current repository before relying on it; the repository's own
code, configuration, and instructions always win over this file.

## Architecture layers

Verify in the current repo; as of the knowledge snapshot, sky-app uses Clean
Architecture with a layer-first source tree:

- `src/domain/` — business models and domain contracts (historically minimal).
- `src/infrastructure/` — data layer: `store/` (Redux slices),
  `services/` (HTTP clients per domain), `constants/` (environment configs),
  `firebase/` and `remote-config/` (Remote Config hydration and readers),
  `analitycs/` (analytics wrappers), `helpers/`, `interfaces/`.
- `src/presentation/` — UI layer: `navigators/`, `screens/` (one folder per
  screen), `components/` (shared UI).
- `src/hooks/`, `src/theme/`, `src/translations/` sit beside the layers.

Keep new code in the layer that owns its responsibility. A screen does not
call Axios directly; it goes through a service (usually via a hook) and reads
state through the store.

## State management

Verify in the current repo; as of the knowledge snapshot, sky-app uses Redux
Toolkit + react-redux + redux-persist with MMKV as the persistence backend:

- New slices go in `src/infrastructure/store/<feature>/<feature>.slice.ts`,
  are registered in the store's `combineReducers`, and export actions,
  selectors (`<feature>State` naming), and the default reducer.
- Dispatch through the typed `useAppDispatch()` from the store index, never a
  raw `useDispatch()`.
- Persistence is allowlist-based. When adding a required field to a persisted
  slice, add a step to the persist config's `migrate` function; old persisted
  state is not reshaped automatically and breaks app upgrades otherwise.
- Ephemeral flow state (carts, exchange, refund, wallet) is intentionally not
  persisted; do not add such slices to the persistence allowlist without an
  explicit requirement.

## Navigation

Verify in the current repo; as of the knowledge snapshot, sky-app uses React
Navigation (native-stack root + bottom tabs):

- Inside a screen, navigate through the `navigation` prop.
- Outside the React tree (services, non-screen hooks), navigate through the
  `rootNavigationRef` exposed by the navigation service module.
- Route names and param lists are typed in the repository's navigation type
  declarations; extend those types when adding a route.

## Environment configuration

Verify in the current repo; as of the knowledge snapshot, environment values
(API base URLs, keys) live in `src/infrastructure/constants/` with one file
per environment selected by an environment-mode module, switched by a
repository-owned script. Never hardcode a URL, key, or host in application
code; add the value to every environment config and read it through the
constants index. HTTP calls go through the Axios client instances defined in
the services layer, not through ad-hoc `axios.create` calls in screens.

## Feature flags

Verify in the current repo; as of the knowledge snapshot, feature flags come
from Firebase Remote Config, hydrated by a Remote Config provider:

- In components, read flags with the repository's `useFeatures()` pattern and
  an `isUsing<FeatureName>` boolean.
- Outside React context, read through the repository's remote-config reader
  helpers.
- Dual-auth migration: reading auth/account state is gated by a dedicated
  account-migration flag. When that flag is ON the `account` slice is
  authoritative; when OFF the legacy `auth` slice is. Any code that reads user
  or login state must branch on this flag exactly as the surrounding code
  does; verify the current flag key in the repository before writing the
  branch.

## Styling

Verify in the current repo; as of the knowledge snapshot, sky-app styles with
the internal mobile design system built on restyle:

- Prefer the design system's `Box`/`Text` primitives and `theme` tokens over
  ad-hoc styles; never hardcode colors.
- For imperative styles, use `StyleSheet.create` with the repository's
  `$`-prefixed constant naming.
- `allowFontScaling` is globally disabled on `Text`/`TextInput`; do not
  re-enable it per component.

## Testing and validation hooks

Verify in the current repo; as of the knowledge snapshot, unit tests live under
`__test__/` with Jest + Testing Library, and the design system is mapped to a
Jest mock. Use the repository's own `package.json` scripts for typecheck,
lint, and tests. Authoring new test suites belongs to `sky-write-code-tests`;
the consolidated gate belongs to `sky-run-local-validation`.

## Platform gotchas

These are recurring native-toolchain failure modes. They are diagnostic
patterns, not instructions to install or reconfigure tooling.

- **CocoaPods drift.** A build failure such as "sandbox is not in sync with
  the Podfile.lock" means the installed pods no longer match the lockfile.
  Two ordered rules: first, if `node_modules` has drifted from the JS
  lockfile, `pod install` resolves against wrong native package versions —
  reinstall JS dependencies with the repository's package manager first (its
  postinstall hook may already run `pod install`). Second, run the CocoaPods
  version the repository's `Gemfile` pins; if the bundler toolchain is broken
  on the machine, a global `pod` of the same pinned version is the acceptable
  substitute, not an arbitrary version.
- **Android launcher is an activity-alias.** The LAUNCHER intent-filter may
  live on an `<activity-alias>` (dynamic app-icon setups do this), so the RN
  CLI cannot resolve the main activity and launch fails with "Activity class
  does not exist" even after a successful build and install. Launch with
  `--main-activity <AliasName>` or explicitly with
  `adb shell am start -n <applicationId>/.<alias>`. Resolve the alias name
  from the repository's `AndroidManifest.xml`, never from memory.
- **New-Architecture redboxes.** A startup redbox naming a native module
  provider that "does not conform" to the module contract is usually a
  library-vs-New-Architecture incompatibility, not a defect in the change
  being implemented. Record it as a pre-existing toolchain finding, verify it
  reproduces on a clean checkout before attributing it, and do not patch
  unrelated libraries as part of the change scope.
