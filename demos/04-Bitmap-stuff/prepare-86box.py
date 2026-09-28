"""Create separate 86Box sources from the protected PC1 originals."""

from pathlib import Path

HERE = Path(__file__).resolve().parent


def make(source: str, target: str, changes: list[tuple[bytes, bytes]]) -> None:
    original = (HERE / "OLD" / source).read_bytes()
    result = original
    for before, after in changes:
        assert result.count(before) == 1, (source, before)
        result = result.replace(before, after, 1)
    output = HERE / target
    if output.exists():
        if output.read_bytes() != result:
            raise FileExistsError(f"Refusing to overwrite edited source: {output}")
    else:
        output.write_bytes(result)


make(
    "demo8c.asm",
    "demo8c-86box.asm",
    [
        (b"VIDEO_SEG       equ 0xB000", b"VIDEO_SEG       equ 0xB800      ; Standalone 86Box V6355D framebuffer"),
    ],
)
make(
    "demo9b.asm",
    "demo9b-86box.asm",
    [
        (b"VIDEO_SEG       equ 0xB000      ; PC1 video RAM segment", b"VIDEO_SEG       equ 0xB800      ; Standalone 86Box V6355D framebuffer"),
        (b"    out PORT_COLOR, al", b"    mov dx, PORT_COLOR          ; Full 16-bit I/O port for 86Box\r\n    out dx, al"),
    ],
)
