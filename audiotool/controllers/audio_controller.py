from audiotool.models.audio import AudioData
from audiotool.audio.player import AudioPlayer
from audiotool.audio.processor import AudioProcessor
from audiotool.audio.io import AudioIO
from typing import Optional, Callable
import numpy as np


class AudioController:
    """音频控制器 - 连接模型和视图"""

    def __init__(self):
        self.audio_data: Optional[AudioData] = None
        self.original_data: Optional[AudioData] = None  # 保存原始数据用于重置
        self.player: Optional[AudioPlayer] = None
        self._on_position_update: Optional[Callable] = None

    def load_audio(self, audio_data: AudioData):
        """加载音频"""
        self.audio_data = audio_data
        # 保存副本用于重置
        self.original_data = AudioData(
            data=audio_data.data.copy(),
            sample_rate=audio_data.sample_rate,
            channels=audio_data.channels,
            dtype=audio_data.dtype
        )
        self.player = AudioPlayer(audio_data)
        self.player.set_position_callback(self._on_position)

    def _on_position(self, position: float):
        """位置更新回调"""
        if self._on_position_update:
            self._on_position_update(position)

    def set_position_callback(self, callback: Callable):
        """设置位置更新回调"""
        self._on_position_update = callback

    def play(self):
        """播放"""
        if self.player:
            self.player.play()

    def pause(self):
        """暂停"""
        if self.player:
            self.player.pause()

    def stop(self):
        """停止"""
        if self.player:
            self.player.stop()

    def seek(self, position: float):
        """跳转"""
        if self.player:
            self.player.seek(position)

    def is_playing(self) -> bool:
        """是否正在播放"""
        return self.player.is_playing() if self.player else False

    def get_position(self) -> float:
        """获取当前位置"""
        return self.player.get_position() if self.player else 0

    def get_duration(self) -> float:
        """获取时长"""
        return self.audio_data.duration if self.audio_data else 0

    # 音频处理效果
    def adjust_volume(self, gain: float):
        """调节音量"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.adjust_volume(
                self.audio_data.data, gain
            )

    def change_speed(self, speed: float):
        """改变速度"""
        if self.audio_data and self.player:
            self.player.set_speed(speed)
            # 实际改变数据
            self.audio_data.data = AudioProcessor.change_speed(
                self.audio_data.data, speed, self.audio_data.sample_rate
            )
            self.player.audio_data = self.audio_data

    def fade_in(self, duration: float):
        """淡入"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.fade_in(
                self.audio_data.data, duration, self.audio_data.sample_rate
            )

    def fade_out(self, duration: float):
        """淡出"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.fade_out(
                self.audio_data.data, duration, self.audio_data.sample_rate
            )

    def reverse(self):
        """反转"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.reverse(self.audio_data.data)

    def normalize(self):
        """标准化"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.normalize(self.audio_data.data)

    def add_noise(self, level: float):
        """添加噪声"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.add_noise(
                self.audio_data.data, level
            )

    def lowpass_filter(self, cutoff: float):
        """低通滤波"""
        if self.audio_data:
            self.audio_data.data = AudioProcessor.lowpass_filter(
                self.audio_data.data, cutoff, self.audio_data.sample_rate
            )

    def reset(self):
        """重置为原始音频"""
        if self.original_data:
            self.audio_data = AudioData(
                data=self.original_data.data.copy(),
                sample_rate=self.original_data.sample_rate,
                channels=self.original_data.channels,
                dtype=self.original_data.dtype
            )
            self.player = AudioPlayer(self.audio_data)
            self.player.set_position_callback(self._on_position)

    def save_wav(self, path: str):
        """保存 WAV"""
        if self.audio_data:
            AudioIO.save_wav(path, self.audio_data)

    def save_pcm(self, path: str):
        """保存 PCM"""
        if self.audio_data:
            AudioIO.save_pcm(path, self.audio_data)
