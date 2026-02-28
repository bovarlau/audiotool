from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen
import numpy as np


class WaveformWidget(QWidget):
    """波形显示组件"""

    position_changed = pyqtSignal(float)  # 位置改变信号

    def __init__(self, parent=None):
        super().__init__(parent)
        self.audio_data = None
        self.playback_position = 0.0  # 播放位置(秒)
        self._channel_colors = [QColor(0, 120, 215), QColor(34, 139, 34)]  # 蓝、绿

    def set_audio_data(self, audio_data):
        """设置音频数据"""
        self.audio_data = audio_data
        self.update()

    def set_playback_position(self, position: float):
        """设置播放位置"""
        self.playback_position = position
        self.update()

    def paintEvent(self, event):
        """绘制波形"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 绘制背景
        painter.fillRect(self.rect(), QColor(30, 30, 30))

        if self.audio_data is None:
            return

        # 绘制网格
        self._draw_grid(painter)

        # 绘制波形
        self._draw_waveform(painter)

        # 绘制播放指针
        self._draw_playhead(painter)

    def _draw_grid(self, painter):
        """绘制网格"""
        pen = QPen(QColor(60, 60, 60))
        painter.setPen(pen)

        # 垂直线
        for i in range(11):
            x = self.width() * i // 10
            painter.drawLine(x, 0, x, self.height())

        # 水平线 (中心线)
        center_y = self.height() // 2
        painter.drawLine(0, center_y, self.width(), center_y)

    def _draw_waveform(self, painter):
        """绘制波形"""
        data = self.audio_data.data
        channels = self.audio_data.channels
        sample_rate = self.audio_data.sample_rate

        # 每通道高度
        ch_height = self.height() // channels

        for ch in range(channels):
            y_offset = ch * ch_height
            color = self._channel_colors[ch % len(self._channel_colors)]
            painter.setPen(QPen(color))

            # 获取通道数据
            if channels == 1:
                ch_data = data.flatten()
            else:
                ch_data = data[:, ch]

            # 下采样绘制
            samples_per_pixel = max(1, len(ch_data) // self.width())

            points = []
            for x in range(self.width()):
                start = x * samples_per_pixel
                end = min(start + samples_per_pixel, len(ch_data))
                if start < len(ch_data):
                    # 取该区间的峰值
                    chunk = ch_data[start:end]
                    y_min = np.min(chunk)
                    y_max = np.max(chunk)

                    # 映射到 y 坐标
                    y1 = y_offset + ch_height - int((y_max + 1) / 2 * ch_height)
                    y2 = y_offset + ch_height - int((y_min + 1) / 2 * ch_height)
                    points.append((x, y1, y2))

            # 绘制
            for x, y1, y2 in points:
                painter.drawLine(x, y1, x, y2)

    def _draw_playhead(self, painter):
        """绘制播放指针"""
        if self.audio_data is None:
            return

        duration = self.audio_data.duration
        if duration <= 0:
            return

        # 计算指针 x 位置
        x = int((self.playback_position / duration) * self.width())

        pen = QPen(QColor(255, 50, 50))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(x, 0, x, self.height())

    def mousePressEvent(self, event):
        """点击跳转到位置"""
        if self.audio_data is None:
            return

        # 计算点击位置对应的时间
        ratio = event.position().x() / self.width()
        position = ratio * self.audio_data.duration
        self.position_changed.emit(position)
