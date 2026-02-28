import numpy as np
import audioop
from scipy.io import wavfile
from audiotool.models.audio import AudioData


def mu_law_decode(data: np.ndarray) -> np.ndarray:
    """mu-Law 解码 (PCMU -> PCM)

    Args:
        data: mu-Law 编码的数据 (uint8)

    Returns:
        解码后的 PCM 数据 (float32, -1 到 1)
    """
    # 使用 audioop.ulaw2lin 进行标准 G.711 mu-law 解码
    raw_bytes = data.tobytes()
    # 解码为 16-bit linear PCM
    decoded_16bit = audioop.ulaw2lin(raw_bytes, 2)
    decoded = np.frombuffer(decoded_16bit, dtype=np.int16).astype(np.float32) / 32768.0

    return decoded.astype(np.float32)


class AudioIO:
    """音频文件读写"""

    @staticmethod
    def load_wav(path: str) -> AudioData:
        """加载 WAV 文件"""
        sample_rate, data = wavfile.read(path)
        # 记录原始 dtype 用于归一化
        orig_dtype = data.dtype
        # 转换为 float32
        if orig_dtype != np.float32:
            data = data.astype(np.float32)
            if orig_dtype == np.int16:
                data /= 32768.0
            elif orig_dtype == np.int32:
                data /= 2147483648.0

        # 确定通道数
        if len(data.shape) == 1:
            channels = 1
            data = data.reshape(-1, 1)
        else:
            channels = data.shape[1]

        return AudioData(data=data, sample_rate=sample_rate, channels=channels, dtype=data.dtype)

    @staticmethod
    def save_wav(path: str, audio: AudioData):
        """保存 WAV 文件"""
        # 确保数据是正确格式
        if audio.channels == 1:
            data = audio.data.flatten()
        else:
            data = audio.data

        # 转换为 int16
        if data.dtype == np.float32:
            data = np.clip(data, -1.0, 1.0)
            data = (data * 32767).astype(np.int16)

        wavfile.write(path, audio.sample_rate, data)

    @staticmethod
    def load_pcm(path: str, sample_rate: int, channels: int, dtype: np.dtype, is_mu_law: bool = False) -> AudioData:
        """加载 PCM 文件

        Args:
            path: 文件路径
            sample_rate: 采样率
            channels: 声道数
            dtype: 采样精度
            is_mu_law: 是否为 mu-Law 编码 (PCMU)
        """
        data = np.fromfile(path, dtype=dtype)

        # mu-Law 解码
        if is_mu_law:
            data = mu_law_decode(data)
            # 重塑为 (samples, channels)
            if channels > 1:
                expected_len = (len(data) // channels) * channels
                data = data[:expected_len]
                data = data.reshape(-1, channels)
            else:
                data = data.reshape(-1, 1)
            return AudioData(data=data, sample_rate=sample_rate, channels=channels, dtype=data.dtype)

        # 重塑为 (samples, channels)
        if channels > 1:
            expected_len = (len(data) // channels) * channels
            data = data[:expected_len]
            data = data.reshape(-1, channels)
        else:
            data = data.reshape(-1, 1)

        # 转换为 float32
        if data.dtype != np.float32:
            data = data.astype(np.float32)
            if dtype == np.int8:
                data /= 128.0
            elif dtype == np.int16:
                data /= 32768.0
            elif dtype == np.int32:
                data /= 2147483648.0

        return AudioData(data=data, sample_rate=sample_rate, channels=channels, dtype=data.dtype)

    @staticmethod
    def save_pcm(path: str, audio: AudioData):
        """保存 PCM 文件"""
        # 转换为原始 dtype
        if audio.dtype == np.float32:
            data = audio.data.flatten()
            # 假设原始是 int16
            data = np.clip(data, -1.0, 1.0)
            data = (data * 32767).astype(np.int16)
        else:
            data = audio.data.flatten()

        data.tofile(path)
