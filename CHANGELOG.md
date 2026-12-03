# Changelog

## v1.0.6 (2026-12-02)

- Map: solid black background behind the map instead of the parchment, since
  map files are coloured for black. The bottom bar no longer clips its
  buttons.
- Collection Depot: its own Norrlog layout (rounded frame, compact like the
  Tradeskill Depot), with the Collected column and Withdraw Uncollected.

## v1.0.5 (2026-12-02)

- Combat abilities window: its 8 slots are drawn like the hotbar's instead
  of the classic art, with the ability icon inset the same way.

## v1.0.4 (2026-12-01)

- Song window: 25 slots instead of 20.

## v1.0.3 (2026-12-01)

Updated for the 2026-12-01 client patch.

- Collection Depot: the new window, bank button and Find Item checkbox come
  through from the patched client.
- Added the patch's new expansion logo frames (`A_FOF`), which the skin's
  animation file would otherwise hide.
- `tools/refresh_live.py` refreshes the live name list the checks use after a
  patch.

## v1.0.2 (2026-11-30)

- Song window: 20 slots instead of 15, so songs no longer overlap in raids.

## v1.0.1 (2026-11-28)

- Raid window: opens at live's size (410x420), can be resized, and its tabs
  stretch with it. It was 0x0 and fixed.
- Notes and books: the reading area is an off-white page with dark text. The
  client draws this text black, so it was unreadable on the dark panel.
- Key ring: live's wording. The "Augmentation" tab is "Hero's Forge" again,
  counts and tooltips say "Key Ring", and the title is "Key Rings".

## v1.0.0 (2026-11-27)

First release.

- Every window drawn in the Norrlog look from code; no third-party art.
- Group window as unit frames with 50px rows.
- Redrawn compass, cursors, selector buttons, slot labels, coins and loot
  buttons.
- Buff window with 40 slots; pet window taller, sizable and closable.
- Close box on tell windows.
- Completed achievements show a green title strip.
