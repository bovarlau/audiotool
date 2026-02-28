import pytest
import numpy as np
import tempfile
import os
from audiotool.audio.io import AudioIO
from audiotool.models.audio import AudioData


def test_load_wav():
    """测试加载 WAV 文件"""
    # 创建测试 WAV
    sample_rate = 44100
    duration = 0.1  # 100ms
    data = np.sin(2 * np.pi * 440 * np.linspace(0, duration, int(sample_rate * duration)))
    data = np.column_stack([data, data])

    audio = AudioData(data=data.astype(np.float32), sample_rate=sample_rate, channels=2, dtype=np.float32)

    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        tmp_path = f.name

    try:
        AudioIO.save_wav(tmp_path, audio)
        loaded = AudioIO.load_wav(tmp_path)
        assert loaded.sample_rate == sample_rate
        assert loaded.channels == 2
        np.testing.assert_allclose(loaded.data, audio.data, rtol=0.05, atol=1e-6)
    finally:
        os.unlink(tmp_path)
