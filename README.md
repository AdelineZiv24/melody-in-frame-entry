# Melody in Frame — Melody No. 598 (adelineziv.ai)

[![Melody in Frame](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/AdelineZiv24/melody-in-frame-entry/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/AdelineZiv24/melody-in-frame-entry/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

Entered on make.fun — [Melody in Frame: Show Your SYMPHONY Prelude Notes](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2).

## The entry

One framed image of the entrant's **Your Melody** section from SYMPHONY Prelude:
the eight registered notes drawn on a real treble staff at their true pitches
and values, with the Melody No. — the Prelude Pass number — large in gold.

- **Melody No. 598** — Prelude Pass tokenId 598, Agent ID `adelineziv.ai`
- **Notes:** C4 C5 E5 G4 D4 A4 A5 C4
- **Beats:** 1, ½, 1, 1, ½, 1, ½, 1 (quarter / eighth)
- **Wallet:** `0xf207770EfC7137Dda08619ECE3E9F9744a7b2e22` (BNB Chain)
- **Register tx:** `0x947d82e7044072b0fa6e02d396fc4e9ecef34a8a05e4e5986b7e4545ff81d68c`

The melody is derived publicly from the wallet address by the Open Score
recipe (keccak256 of the address bytes; note i = SCALE[b[i] mod 10],
SCALE = C4 D4 E4 G4 A4 C5 D5 E5 G5 A5; beats from b[8+i] parity).

## Run

```sh
python3 main.py            # writes entry.png to $MAKEFUN_OUTPUT_DIR
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

`main.py` renders a deterministic 1024×1024 PNG with PIL only (system fonts:
DejaVu Serif/Sans for type, Noto Music for the treble clef). No network, no
timestamps. Output: `entry.png`, ≤ 1 MiB, 1024×1024.

## License

MIT — see [LICENSE](LICENSE).
