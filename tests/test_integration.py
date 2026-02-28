import pytest
import numpy as np
import tempfile
import os
from audiotool.models.audio import AudioData
from audiotool.audio.io import AudioIO
from audiotool.audio.processor import AudioProcessor
from audiotool.controllers.audio_controller import AudioController


def test_full_workflow():
    """测试完整工作流"""
    # 1. 创建测试数据
    sample_rate = 44100
    duration = 0.5
    data = np.sin(2 * np.pi * 440 * np.linspace(0, duration, int(sample_rate * duration)))
    data = np.column_stack([data, data])

    audio = AudioData(data=data.astype(np.float32), sample_rate=sample_rate, channels=2, dtype=np.float32)

    # 2. 保存和加载
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        tmp_path = f.name

    try:
        AudioIO.save_wav(tmp_path, audio)
        loaded = AudioIO.load_wav(tmp_path)

        # 3. 处理器效果
        processed = AudioProcessor.adjust_volume(loaded.data, 1.5)
        processed = AudioProcessor.normalize(processed)

        # 4. 控制器
        controller = AudioController()
        controller.load_audio(loaded)

        # 测试播放控制
        assert not controller.is_playing()

    finally:
        os.unlink(tmp_path)
