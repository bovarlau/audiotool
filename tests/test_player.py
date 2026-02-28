import pytest
import numpy as np
from audiotool.audio.player import AudioPlayer
from audiotool.models.audio import AudioData


def test_player_creation():
    """测试播放器创建"""
    data = np.random.randn(44100, 2).astype(np.float32) * 0.1
    audio = AudioData(data=data, sample_rate=44100, channels=2, dtype=np.float32)
    player = AudioPlayer(audio)
    assert player.sample_rate == 44100
    assert player.channels == 2
