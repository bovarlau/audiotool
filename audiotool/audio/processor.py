import numpy as np
from scipy.signal import butter, lfilter


class AudioProcessor:
    """音频处理效果"""

    @staticmethod
    def adjust_volume(data: np.ndarray, gain: float) -> np.ndarray:
        """调节音量

        Args:
            data: 音频数据
            gain: 增益 (0-2.0)
        """
        return data * gain

    @staticmethod
    def change_speed(data: np.ndarray, speed: float, sample_rate: int) -> np.ndarray:
        """改变播放速度 (重采样)

        Args:
            data: 音频数据
            speed: 速度倍数 (0.25-2.0)
            sample_rate: 采样率
        """
        if speed == 1.0:
            return data

        # 计算新长度
        if data.ndim == 1:
            new_length = int(len(data) / speed)
            indices = np.linspace(0, len(data) - 1, new_length)
            return np.interp(indices, np.arange(len(data)), data).astype(data.dtype)
        else:
            new_length = int(data.shape[0] / speed)
            result = np.zeros((new_length, data.shape[1]), dtype=data.dtype)
            for ch in range(data.shape[1]):
                indices = np.linspace(0, data.shape[0] - 1, new_length)
                result[:, ch] = np.interp(indices, np.arange(data.shape[0]), data[:, ch])
            return result

    @staticmethod
    def fade_in(data: np.ndarray, duration: float, sample_rate: int) -> np.ndarray:
        """淡入效果

        Args:
            data: 音频数据
            duration: 淡入时长(秒)
            sample_rate: 采样率
        """
        samples = int(duration * sample_rate)
        samples = min(samples, len(data))

        result = data.copy()
        if data.ndim == 1:
            fade = np.linspace(0, 1, samples)
            result[:samples] *= fade
        else:
            fade = np.linspace(0, 1, samples).reshape(-1, 1)
            result[:samples] *= fade
        return result

    @staticmethod
    def fade_out(data: np.ndarray, duration: float, sample_rate: int) -> np.ndarray:
        """淡出效果

        Args:
            data: 音频数据
            duration: 淡出时长(秒)
            sample_rate: 采样率
        """
        samples = int(duration * sample_rate)
        samples = min(samples, len(data))

        result = data.copy()
        if data.ndim == 1:
            fade = np.linspace(1, 0, samples)
            result[-samples:] *= fade
        else:
            fade = np.linspace(1, 0, samples).reshape(-1, 1)
            result[-samples:] *= fade
        return result

    @staticmethod
    def reverse(data: np.ndarray) -> np.ndarray:
        """音频反转"""
        return data[::-1]

    @staticmethod
    def normalize(data: np.ndarray) -> np.ndarray:
        """音频标准化"""
        max_val = np.max(np.abs(data))
        if max_val > 0:
            return data / max_val
        return data

    @staticmethod
    def add_noise(data: np.ndarray, level: float) -> np.ndarray:
        """添加噪声

        Args:
            data: 音频数据
            level: 噪声级别 (0-0.1)
        """
        noise = np.random.randn(*data.shape) * level
        return data + noise

    @staticmethod
    def lowpass_filter(data: np.ndarray, cutoff: float, sample_rate: int) -> np.ndarray:
        """低通滤波

        Args:
            data: 音频数据
            cutoff: 截止频率 (Hz)
            sample_rate: 采样率
        """
        # 设计低通滤波器
        nyquist = sample_rate / 2
        normalized_cutoff = cutoff / nyquist
        b, a = butter(8, normalized_cutoff, btype='low')

        if data.ndim == 1:
            return lfilter(b, a, data)
        else:
            result = np.zeros_like(data)
            for ch in range(data.shape[1]):
                result[:, ch] = lfilter(b, a, data[:, ch])
            return result
