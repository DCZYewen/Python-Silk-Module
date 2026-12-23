import asyncio
import re
import wave
from io import BytesIO

import pytest

import pysilk
from utils import VECTORS, tencent_stream

pytestmark = pytest.mark.decoder


def reference_cases():
    # The SDK generates the FEC references with simulated loss (-loss 10).
    # File decoding has no packet-loss simulation.
    for path in sorted((VECTORS / "output").glob("testvector_output_*.pcm")):
        name = path.stem[len("testvector_output_"):]
        if "_loss_FEC" in name:
            continue
        rate = 24000
        suffix = re.search(r"_(\d+)_(k?Hz)_out$", name)
        if suffix:
            rate = int(suffix[1]) * (1000 if suffix[2] == "kHz" else 1)
            name = name[:suffix.start()]
        yield pytest.param(name, rate, path, id=path.stem)


@pytest.mark.sync
@pytest.mark.pcm
@pytest.mark.parametrize("name,rate,output", reference_cases())
def test_sdk_decode(name, rate, output):
    stream = (VECTORS / "bitstream" / f"payload_{name}.bit").read_bytes()
    assert pysilk.decode(stream, sample_rate=rate) == output.read_bytes()


@pytest.mark.parametrize("decoder,from_file", [
    pytest.param(pysilk.decode, False, marks=pytest.mark.sync),
    pytest.param(pysilk.decode_file, True, marks=pytest.mark.sync),
    pytest.param(pysilk.async_decode, False, marks=pytest.mark.async_),
    pytest.param(pysilk.async_decode_file, True, marks=pytest.mark.async_),
])
@pytest.mark.parametrize("to_wav", [
    pytest.param(False, marks=pytest.mark.pcm),
    pytest.param(True, marks=pytest.mark.wav),
])
def test_tencent_decode(decoder, from_file, to_wav, tmp_path):
    name = "16_kHz_60_ms_12_kbps"
    source = tencent_stream((VECTORS / "bitstream" / f"payload_{name}.bit").read_bytes())
    expected = (VECTORS / "output" / f"testvector_output_{name}_16_kHz_out.pcm").read_bytes()
    if from_file:
        path = tmp_path / "input.silk"
        path.write_bytes(source)
        source = str(path)

    result = decoder(source, sample_rate=16000, to_wav=to_wav)
    if asyncio.iscoroutine(result):
        result = asyncio.run(result)
    if to_wav:
        with wave.open(BytesIO(result), "rb") as wav:
            assert wav.getframerate() == 16000
            assert wav.getnchannels() == 1
            assert wav.getsampwidth() == 2
            result = wav.readframes(wav.getnframes())
    assert result == expected
