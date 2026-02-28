import pytest
import numpy as np
from audiotool.models.audio import AudioData


def test_audio_data_creation():
    """测试 AudioData 创建"""
    data = np.random.randn(44100, 2)  # 1秒立体声
    audio = AudioData(data=data, sample_rate=44100, channels=2, dtype=np.float32)
    assert audio.sample_rate == 44100
    assert audio.channels == 2
    assert audio.duration == 1.0


def test_audio_data_get_channel():
    """测试获取单通道"""
    data = np.array([[1.0, 0.5], [0.5, 1.0], [1.0, 0.5]])
    audio = AudioData(data=data, sample_rate=44100, channels=2, dtype=np.float32)
    ch0 = audio.get_channel(0)
    np.testing.assert_array_equal(ch0, np.array([1.0, 0.5, 1.0]))
