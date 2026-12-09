# Physical desktop release validation

**Status: BLOCKED in the agent environment.** No Wayland session, Android
phone, `/dev/uinput`, GNOME or Hyprland compositor was accessible. Mock tests
are not a substitute. Execute this plan on disposable or explicitly authorized
systems. Do not kill the compositor or modify privileged device rules merely to
force an error.

## Capture environment and evidence

Use a private working directory for logs; they can contain hostnames, network
addresses or sensitive desktop activity. **Never record or publish the pairing
QR, pairing key, tokens or screen contents.** Redact identifying details before
sharing evidence.

```sh
mkdir -p "$HOME/tandem-validation"
uname -a | tee "$HOME/tandem-validation/kernel.txt"
cat /etc/os-release | tee "$HOME/tandem-validation/os.txt"
printf 'desktop=%s session=%s wayland=%s\n' "$XDG_CURRENT_DESKTOP" \
  "$XDG_SESSION_TYPE" "$WAYLAND_DISPLAY" | tee "$HOME/tandem-validation/session.txt"
ls -l /dev/uinput /dev/input/by-id 2>&1 | tee "$HOME/tandem-validation/input.txt"
adb devices -l | tee "$HOME/tandem-validation/android-devices.txt"
```

For GNOME add `gnome-shell --version` and, where available,
`gdbus introspect --session --dest org.gnome.Mutter.RemoteDesktop --object-path /org/gnome/Mutter/RemoteDesktop`.
For Hyprland add `hyprctl version`, `hyprctl monitors -j` and
`hyprctl devices -j`. Save sanitized daemon logs from Tandem's live view and
`adb logcat -s StreamSession` when relevant. Record phone model, Android
version, monitors, resolutions, positions and scales.

## GNOME procedure

1. Start Tandem and pair a phone. Verify the virtual display appears, and
   touches land at its corners and centre without moving the physical pointer.
2. Exercise simultaneous contacts and drags. Reset pairing while a contact is
   down; observe the touch-disabled status and quarantine if work is pending.
3. In the live view press `d`, wait for the owned RemoteDesktop and screencast
   session to end, then choose **Start Tandem**. Re-pair and verify the new
   display, mapping, multi-touch and absence of stuck contacts.
4. If a real D-Bus timeout or disconnect occurs naturally, capture its log,
   verify input is disabled, and repeat the explicit stop/start procedure. A
   delayed acknowledgement must not re-enable the quarantined surface. Do not
   assert that an already-submitted remote call was cancelled.
5. Repeat after a display layout or scale change. Record any failure to reattach.

## Hyprland procedure

1. Record `hyprctl monitors -j` and `hyprctl devices -j` before and during a
   session. Confirm exactly one Tandem touch device and the expected seat
   permissions; do not alter `/dev/uinput` permissions without authorization.
2. Verify corners, centre, drags, multiple contacts, multiple monitors and
   display scales. Confirm touches target only the Tandem output.
3. On an authorized disposable setup, exercise device recreation and an
   interrupted gesture. Check that contacts are released, there are no
   duplicate devices or stale mappings, and new gestures work.
4. If compositor restart testing is authorized, record its impact and confirm
   rediscovery, cleanup and mapping afterwards. This interrupts the session.

## Record for each case

| Field | Record |
|---|---|
| UTC date and tester | |
| OS, kernel, desktop/compositor version | |
| Phone model and Android version | |
| Monitor geometry, scale, input permissions/device | |
| Test case and exact steps | |
| Expected and actual behavior | |
| Sanitized logs and screenshots (no QR or sensitive screen content) | |
| Result: VERIFIED / PARTIALLY VERIFIED / NOT VERIFIED / BLOCKED | |
| Follow-up issue and owner | |
