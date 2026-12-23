import wave
from io import BytesIO
from typing import BinaryIO


class Wave:
    @staticmethod
    def pcm2wav(obj: BinaryIO, frame_rate=24000, *, ac=1) -> bytes:
        res = BytesIO()
        with wave.Wave_write(res) as wav:
            wav.setframerate(frame_rate)
            wav.setsampwidth(ac * 2)
            wav.setnchannels(ac)
            wav.writeframes(obj.read())
        return res.getvalue()

    @staticmethod
    def wav2pcm(obj: BinaryIO) -> bytes:
        with wave.Wave_read(obj) as wav:
            if wav.getcomptype() != "NONE":
                raise wave.Error("Unsupport with-compressed wave file")
            if wav.getsampwidth() != 2:
                raise wave.Error("SILK encoding requires 16-bit PCM")
            pcm = wav.readframes(wav.getnframes())
            channels = wav.getnchannels()
            if channels == 1:
                return pcm
            # Keep the first channel, preserving both bytes of each sample.
            return memoryview(pcm).cast("h")[::channels].tobytes()
