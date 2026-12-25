# Brightness control

Historical v0.5.1 contract. See [Brightness ownership](color-only.md) for
the v0.5.2 selector, migration and Color only policy. The two original
brightness modes retain the behavior specified below.

## User-facing settings

The existing **Brightness** (1–100%, default 80%) retains its entity ID and
stored key. It is the output ceiling in adaptive mode and the target in
constant mode.

- **Adaptive brightness** (switch, default on): follow the brightness of the
  picture. Turning it off uses the configured Brightness for coloured regions.
- **Minimum brightness** (number, 0–100%, default 0%): in adaptive mode, raise
  the peak RGB component to at least this percentage, bounded by Brightness.
  It is an absolute percentage of full output, not a fraction of Brightness.
  It is ignored in constant mode. If set higher than Brightness, the effective
  minimum is capped without rewriting the stored value.

Both controls are on the device's Configuration panel and options form, can
be used in automations, and take effect on the next send without reclaiming
lights or restarting capture. Existing entries require no migration. Missing
new options mean adaptive brightness on, minimum brightness zero. Resetting
these settings to defaults removes their stored keys.

## Colour and lifecycle contract

The policy is applied to each interpolated engine RGB colour in `LightState`,
before warm glow and start/resume fade-in. It is shared by the Home Assistant
lights, Hue entertainment and combined outputs. No output-specific commands
or timing are changed. All RGB components are scaled by the same factor;
colour selection, intensity, regional sampling, and saturation are unchanged.

For a nonblack RGB colour `rgb`, let `p = max(rgb)` and `B = Brightness / 100`.
The original peak is `p * B`. The requested floor is `min(B, minimum / 100)`
when adaptive, or `B` when constant. To preserve transitions to black, the
floor is tapered by `min(1, p / (BLACK_LEVEL / 255))`. Use the greater of the
original peak and tapered floor and scale the RGB components proportionally.
With adaptive on and minimum zero the original RGB computation is unchanged.

Exact black still uses the original warm glow. Very dark interpolated colours
are deliberately exempt from the full floor; they fade continuously to glow.
The existing black hold, no-picture timeout, TV-off detection, first claim
fade, light test (which uses Brightness), release/restore, retry and scheduling
paths are not changed. Brightness is an output target, not a guarantee of equal
perceived luminance across hues or physical bulbs.

## Regression coverage

- Original adaptive output and default storage shape.
- Constant brightness, hue/saturation preservation, absolute minimum and cap.
- Black glow, smooth taper to black and initial fade-in.
- Reading invalid stored values, round trip and resetting defaults.
- Options flow, translated configuration entities, live setting updates without
  restarting the stream, and diagnostics.
- Run all upstream tests and Ruff checks before deployment or submitting a PR.
