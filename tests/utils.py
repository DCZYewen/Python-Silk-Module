from pathlib import Path

VECTORS = (Path(__file__).resolve().parents[1] / "third_party" / "SILKCodec"
           / "SILK_SDK_SRC_ARM" / "test_vectors")


def tencent_stream(standard: bytes) -> bytes:
    # SDK files terminate with -1. Tencent uses a prefix and ends at EOF.
    assert standard.startswith(b"#!SILK_V3") and standard.endswith(b"\xff\xff")
    return b"\x02" + standard[:-2]
