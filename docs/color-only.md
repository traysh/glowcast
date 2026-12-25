# Brightness ownership (v0.5.2)

Builds on [brightness control](brightness-control.md); that specification and
its regression tests remain applicable to adaptive and fixed modes.

## Contract

- **Brightness mode** replaces the v0.5.1 Adaptive brightness switch, in both
  the configuration entities and the options screen. Adaptive and Fixed
  retain v0.5.1 brightness defaults, floor, taper, glow, fade-in, black hold,
  no-picture release, rate limits and full-state restoration. Existing
  `adaptive_brightness: false` reads as Fixed; absent/true reads as Adaptive.
  No config-entry version bump. The obsolete switch registry entry is removed;
  automations referencing it must use `select.select_option` on the new entity.
- The stored legacy boolean remains the backward-compatible fallback. Only
  `brightness_mode: color_only` is additionally stored when selected. The
  sliders retain their values when not applicable; switching modes does not
  erase them. Resetting to defaults removes optional keys as before.
- Color only is an ownership policy for Home Assistant light outputs, including
  the HA part of a combined output, not Hue Entertainment. Hue keeps the last
  selected adaptive/fixed behaviour and existing sliders. No new dependency on
  Adaptive Lighting or any particular dimmer.
- While Color only controls an output, service calls omit brightness (including
  restores, standalone/streaming light tests, retry and no-picture release).
  Never intentionally turn on a light that HA reports off, or turn off any
  light. An explicitly selected group with an off/unavailable member is skipped
  to avoid powering it on; Follow group already expands members to individual
  lights. An off/on cycle invalidates cached sent colour. External changes of
  brightness alone do not trigger another command for unchanged chromaticity.
- Colour-only chromaticity is independent of the two brightness sliders,
  including initial fade-in and near-black warm glow. Intensity, liveliness and
  rate continue to work. A black picture uses the existing hold, then warm
  chromaticity at the externally managed brightness. Actual perceived light
  output can still vary by hue or device even with an unchanged brightness.
- Release restores only the known original colour of a light that was touched,
  was on at the claim and remains on. Lights originally off have no original
  colour to restore. Rapid reclaims cache colour separately from brightness
  and power so late state reports do not restore obsolete brightness.
- Entering Color only live cancels queued old-mode sends, retains the original
  colour snapshot, and hands brightness/power to external controllers. Leaving
  Color only live takes the currently reported brightness/power as the new
  restore baseline, while retaining the original colour if available. Already
  transmitted commands cannot be recalled. Selecting the mode while an idle
  light test is running updates its output too.
- HA light drivers must support colour-only commands without resetting their
  brightness. State checks are best effort: an external power command can race
  between the check and device execution; HA offers no atomic conditional
  `turn_on`. For Adaptive Lighting, keep brightness adaptation enabled and
  colour adaptation disabled on syncing lights (e.g. using an automation).

## Regression checklist

Run the entire upstream pytest suite and lint, not just the new tests.
New coverage: mode migration/round-trip, live mode updates, independent
chromaticity and black/fade behaviour, no brightness in service data, power
changes, cache deduplication, colour-only release and quick reclaim, explicit
mixed-power groups, combined-output chromaticity. Validate on real HA devices
with Adaptive Lighting and an external dimmer; inspect service calls and
brightness before/during/after syncing.

## Validation of this fork release

On the exact fork parent `6031867b4e75e8991ae27fec040428bac10d6976`:

- 475 tests passed from the HA-independent core, settings, composite,
  scheduling, generic architecture, release ZIP and link-check test modules.
  The HA-dependent package initializers and shared HA fixtures were bypassed
  in the local test runner; production core modules were loaded unchanged.
- 14 selected HA light-output tests passed using a minimal simulated HA state
  registry and service recorder, including all seven new colour-only output
  tests. These are not a substitute for running against Home Assistant itself.
- The full HA-dependent suite and Ruff were not run in the local environment:
  the repository targets Python 3.14 and the pinned HA test dependencies were
  unavailable. Run the existing `.github/workflows/ci.yml` or its pytest and
  Ruff commands on a suitable environment before upstream submission.
