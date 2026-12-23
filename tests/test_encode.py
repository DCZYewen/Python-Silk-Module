import asyncio
import wave
from io import BytesIO

import pytest

import pysilk
from utils import VECTORS, tencent_stream

pytestmark = pytest.mark.encoder


@pytest.fixture(scope="module")
def pcm():
    data = (VECTORS / "input/testvector_input_44100_Hz.pcm").read_bytes()
    # The SDK discards incomplete final frames, while pysilk pads them.
    frame_bytes = 44100 * 20 // 1000 * 2
    return data[:len(data) // frame_bytes * frame_bytes]


@pytest.fixture(scope="module")
def expected():
    return tencent_stream((VECTORS / "bitstream/payload_44100_Hz_20_ms_7_kbps.bit").read_bytes())


@pytest.mark.parametrize("encoder,from_file", [
    pytest.param(pysilk.encode, False, marks=pytest.mark.sync),
    pytest.param(pysilk.encode_file, True, marks=pytest.mark.sync),
    pytest.param(pysilk.async_encode, False, marks=pytest.mark.async_),
    pytest.param(pysilk.async_encode_file, True, marks=pytest.mark.async_),
])
@pytest.mark.parametrize("format_name", [
    pytest.param("pcm", marks=pytest.mark.pcm),
    pytest.param("wav", marks=pytest.mark.wav),
])
def test_encode(encoder, from_file, format_name, pcm, expected, tmp_path):
    source = pcm
    if format_name == "wav":
        buffer = BytesIO()
        with wave.open(buffer, "wb") as wav:
            wav.setparams((1, 2, 44100, 0, "NONE", "not compressed"))
            wav.writeframes(pcm)
        source = buffer.getvalue()
    if from_file:
        path = tmp_path / ("input." + format_name)
        path.write_bytes(source)
        source = str(path)

    result = encoder(source, sample_rate=44100, data_rate=7000)
    if asyncio.iscoroutine(result):
        result = asyncio.run(result)
    assert result == expected
