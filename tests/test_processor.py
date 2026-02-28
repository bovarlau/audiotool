import pytest
import numpy as np
from audiotool.audio.processor import AudioProcessor


def test_adjust_volume():
    """测试音量调节"""
    data = np.array([0.5, -0.5, 0.25, -0.25])
    result = AudioProcessor.adjust_volume(data, 2.0)
    np.testing.assert_array_almost_equal(result, np.array([1.0, -1.0, 0.5, -0.5]))


def test_reverse():
    """测试音频反转"""
    data = np.array([1.0, 2.0, 3.0, 4.0])
    result = AudioProcessor.reverse(data)
    np.testing.assert_array_equal(result, np.array([4.0, 3.0, 2.0, 1.0]))


def test_normalize():
    """测试标准化"""
    data = np.array([0.5, -0.5, 0.25, -0.25])
    result = AudioProcessor.normalize(data)
    assert np.max(np.abs(result)) == 1.0


def test_add_noise():
    """测试添加噪声"""
    np.random.seed(42)
    data = np.zeros(1000)
    result = AudioProcessor.add_noise(data, 0.1)
    assert np.std(result) > 0
