import numpy as np
import sounddevice as sd
from audiotool.models.audio import AudioData
from typing import Optional, Callable


class AudioPlayer:
    """音频播放引擎"""

    def __init__(self, audio_data: AudioData):
        self.audio_data = audio_data
        self.sample_rate = audio_data.sample_rate
        self.channels = audio_data.channels
        self._position = 0  # 当前播放位置(样本数)
        self._is_playing = False
        self._speed = 1.0
        self._stream: Optional[sd.OutputStream] = None
        self._on_position_update: Optional[Callable] = None

    def play(self):
        """开始播放"""
        if self._is_playing:
            return

        self._is_playing = True

        # 创建输出流
        def callback(outdata, frames, time_info, status):
            if status:
                print(f"Playback error: {status}")

            start = self._position
            end = start + frames

            # 应用速度调整
            if self._speed != 1.0:
                # 重采样逻辑在 processor 中处理，这里直接播放
                pass

            if start >= len(self.audio_data.data):
                # 播放完毕
                self._is_playing = False
                self._position = 0
                outdata.fill(0)
                return

            # 复制数据到输出
            if self.channels == 1:
                if end > len(self.audio_data.data):
                    remaining = len(self.audio_data.data) - start
                    outdata[:remaining, 0] = self.audio_data.data[start:start + remaining].flatten()
                    outdata[remaining:, 0] = 0
                else:
                    outdata[:, 0] = self.audio_data.data[start:end].flatten()
            else:
                if end > len(self.audio_data.data):
                    remaining = len(self.audio_data.data) - start
                    outdata[:remaining] = self.audio_data.data[start:start + remaining]
                    outdata[remaining:] = 0
                else:
                    outdata[:] = self.audio_data.data[start:end]

            self._position = end

            # 回调更新位置
            if self._on_position_update:
                self._on_position_update(self._position / self.sample_rate)

        self._stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype=np.float32,
            callback=callback
        )
        self._stream.start()

    def pause(self):
        """暂停播放"""
        self._is_playing = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

    def stop(self):
        """停止播放并重置位置"""
        self.pause()
        self._position = 0
        if self._on_position_update:
            self._on_position_update(0)

    def seek(self, position: float):
        """跳转到指定位置(秒)"""
        self._position = int(position * self.sample_rate)
        self._position = min(self._position, len(self.audio_data.data))

    def set_speed(self, speed: float):
        """设置播放速度"""
        self._speed = speed

    def is_playing(self) -> bool:
        """是否正在播放"""
        # 检查 stream 是否存在且正在运行
        if self._stream is not None:
            return self._stream.running
        return False

    def get_position(self) -> float:
        """获取当前播放位置(秒)"""
        return self._position / self.sample_rate

    def set_position_callback(self, callback: Callable):
        """设置位置更新回调"""
        self._on_position_update = callback
