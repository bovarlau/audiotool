import numpy as np
from typing import Optional


class AudioData:
    """音频数据模型"""

    def __init__(self, data: np.ndarray, sample_rate: int, channels: int, dtype: np.dtype):
        self.data = data
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype

    @property
    def duration(self) -> float:
        """获取音频时长(秒)"""
        return len(self.data) / self.sample_rate

    def get_channel(self, idx: int) -> np.ndarray:
        """获取指定通道的数据"""
        if self.channels == 1:
            return self.data.flatten()
        return self.data[:, idx]

    def set_data(self, data: np.ndarray):
        """设置新的音频数据"""
        self.data = data
