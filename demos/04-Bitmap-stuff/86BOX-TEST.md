# 86Box test of the 192-line bitmap demos

Status (28 September 2026): **`D8C86.COM` and `D9B86.COM` visually confirmed by the user in 86Box.** DOS text and ordinary CGA still await an explicit report. The Windows computer-use helper was unavailable, so the observations below come from the user, not an agent screenshot. The 192-line register setting was retained in the source; the exact number of displayed scanlines was not independently measured. PR #8135 documented the earlier 160×200×16 test and is unchanged.

## Selected programs

| 86Box program | Input | Keys | Hardware exercised |
|---|---|---|---|
| `D8C86.COM` (`demo8c-86box.asm`) | `BANDS.BMP` (160×200, initial image) or `TALL_C64.BMP` (160×600, scrolling) | Up/Down or `<`/`>`, Space auto-scroll, V VSync, R reset, Esc/Q exit | V6355D register `0x65=0x08`, packed 160×192×16, palette RAM, CGA even/odd banks, CRTC R12/R13, 8 KB circular bank wrap |
| `D9B86.COM` (`demo9b-86box.asm`) | `BANDS.BMP`, `ANOMALY.BMP` (320×200, downsampled), or `TALL_C64.BMP` | S/H/T/B/M effects, 1–6 shake intensity, arrows/PgUp/PgDn/Home/End navigation, V VSync, R reset, Esc exit | V6355D register `0x65=0x08`, palette RAM, CRTC R12/R13 word addressing, gap patching, tall-image RAM viewport |

These are the final PC1 versions documented in `README.md`; known broken or superseded demos were omitted. `BANDS.BMP`, `ANOMALY.BMP`, and `TALL_C64.BMP` are unmodified inputs. The original PC1 screenshots are `demo8C.png` and `demo9b.png`. Smooth circular scrolling and clean vertical effects described in the original README are **real PC1 observations**. The 86Box observations are recorded separately below.

## Source and build

`OLD/MANIFEST.md` records the source commit and SHA-256 hashes for the original `.asm` and `.COM` files. Its four copies matched the originals byte for byte when created. Do not overwrite `OLD/`.

The separate 86Box sources change only `VIDEO_SEG` from `B000h` to `B800h`, plus the one `demo9b` border-color write from `out PORT_COLOR, al` to `mov dx, PORT_COLOR` / `out dx, al`. All other `IN`/`OUT` instructions in both selected sources use `DX`; no `INSB`/`OUTSB` occurs. The full port constants remain `0x3D4`, `0x3D5`, `0x3D8`, `0x3D9`, `0x3DA`, `0x3DD`, and `0x3DE`. The original 192-line register value, CRTC start address logic, CGA interlacing, palette writes, and `0x80` palette-session close remain in place. This adaptation does not work around untested emulator behavior.

Run from this directory:

```powershell
python prepare-86box.py
nasm -f bin -o D8C86.COM demo8c-86box.asm
nasm -f bin -o D9B86.COM demo9b-86box.asm
```

Both ordinary NASM builds completed without warnings, including port-operand warnings. `-w+all` additionally reports NASM section-crossing relocation warnings throughout the old `.COM` sources; these are unrelated to port operands. As a baseline check, rebuilding both protected `.asm` sources reproduced their original `.COM` files byte for byte. Rebuilding the protected `demo9b.asm` emitted the expected `unsigned byte exceeds bounds` warning at its immediate `out PORT_COLOR, al`; the 86Box source removes that instruction. Verify the protected copies with:

```powershell
@('demo8c.asm','DEMO8C.COM','demo9b.asm','DEMO9B.COM') | ForEach-Object {
    if ((Get-FileHash $_ -Algorithm SHA256).Hash -ne (Get-FileHash (Join-Path OLD $_) -Algorithm SHA256).Hash) { throw "OLD differs: $_" }
}
```

## Isolated emulator setup and observations

The local test directory is `D:\86box-v6355d-pc1labs-test`, copied from the earlier separate V6355D test build. Its `HDD.vhd` was SHA-256 identical to the source test disk when copied; the installed `D:\86Box-Windows-64-b9001\86Box.exe` was not changed. Windows reported the copied VHD detached before 86Box launched. The test configuration uses Generic XT, NEC V20, Yamaha V6355D, true-colour output, XT IDE, and an XT floppy controller. The test floppy `PC1LABS.IMG` contains the two demos, the existing `CB86C.COM` and `CB86H.COM` controls, and the three BMP files. The VHD is a test copy; Windows could not mount it without elevation, so the floppy carries the programs.

The separate 86Box process (`PC1-Labs-192-test - 86Box 7.0`) started and remained responsive during the test. Visual observations below came from the user.

User report, 28 September 2026: `D8C86.COM BANDS.BMP` displayed bands of colors that moved up and down with the Up/Down keys; Space started automatic up/down motion. The user also ran the supplied `ANOMALY.BMP` and `TALL_C64.BMP`, said both looked correct, and judged `D8C86` fine. This confirms visible rendering and the reported controls in the 86Box 192-line configuration. The report did not measure the line count, isolate behavior at the 8 KB wrap, or explicitly compare a captured image pixel for pixel with `demo8C.png`.

User report, 28 September 2026: `D9B86.COM` worked with all three BMP files on the test floppy (`BANDS.BMP`, `ANOMALY.BMP`, `TALL_C64.BMP`). The user tried all `demo9` effects and said they all looked good. This confirms the reported 86Box effect behavior, but it is not an independent scanline count or a pixel-level screenshot comparison. Tall-image navigation was not specifically reported.

The `D9B86` border-color loading indicator was **not removed**. During BMP decoding, before graphics mode setup, the program still cycles port `0x3D9` once per image row. The only change there was to address that full port through `DX`. The absence of a visible loading effect has not been diagnosed; the brief load and display of the border are possible factors. No change was made to address it.

Pending: explicit DOS-text and ordinary-CGA control observations. Do not extend the user reports to these untested cases.

For the remaining controls, return to DOS between programs:

```text
CB86C.COM
```

Check DOS text and ordinary CGA with `CB86C.COM` separately. `CB86H.COM` remains the existing 160×200×16 control if needed. To exercise `D8C86` motion across the bank boundary later, scroll `TALL_C64.BMP` far enough; a 200-row BMP allows only eight rows of scroll. Do not extend PR claims beyond the specific observations recorded above.
