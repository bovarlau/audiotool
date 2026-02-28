# AudioTool Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现一个本地音频处理工具，支持 WAV/PCM 加载保存、播放控制、实时波形显示和7种音频处理效果。

**Architecture:** 模块化架构，分为 models、views、controllers、audio、widgets、utils 六个包。按 TDD 流程，先写测试再实现。

**Tech Stack:** PyQt6 + sounddevice + numpy + scipy

---

## Task 1: 项目基础结构搭建

**Files:**
- Create: `audiotool/__init__.py`
- Create: `audiotool/models/__init__.py`
- Create: `audiotool/views/__init__.py`
- Create: `audiotool/controllers/__init__.py`
- Create: `audiotool/audio/__init__.py`
- Create: `audiotool/widgets/__init__.py`
- Create: `audiotool/utils/__init__.py`

**Step 1: Create all __init__.py files**

```python
# audiotool/__init__.py
"""AudioTool - 本地音频处理工具"""
__version__ = "0.1.0"

# All other __init__.py files can be empty
```

**Step 2: Run test to verify structure**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && python -c "import audiotool; print(audiotool.__version__)"`
Expected: Output "0.1.0"

**Step 3: Commit**

```bash
git add audiotool/
git commit -m "feat: create project structure"
```

---

## Task 2: AudioData 模型类

**Files:**
- Create: `audiotool/models/audio.py`
- Test: `tests/test_audio_data.py`

**Step 1: Write the failing test**

```python
# tests/test_audio_data.py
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
```

**Step 2: Run test to verify it fails**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_audio_data.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'audiotool'"

**Step 3: Write minimal implementation**

```python
# audiotool/models/audio.py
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
        if self.channels == 1:
            return len(self.data) / self.sample_rate
        return len(self.data) / self.sample_rate

    def get_channel(self, idx: int) -> np.ndarray:
        """获取指定通道的数据"""
        if self.channels == 1:
            return self.data
        return self.data[:, idx]

    def set_data(self, data: np.ndarray):
        """设置新的音频数据"""
        self.data = data
```

**Step 4: Run test to verify it passes**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_audio_data.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add audiotool/models/audio.py tests/test_audio_data.py
git commit -m "feat: add AudioData model class"
```

---

## Task 3: AudioIO 文件读写

**Files:**
- Create: `audiotool/audio/io.py`
- Test: `tests/test_audio_io.py`

**Step 1: Write the failing test**

```python
# tests/test_audio_io.py
import pytest
import numpy as np
import tempfile
import os
from audiotool.audio.io import AudioIO
from audiotool.models.audio import AudioData

def test_load_wav():
    """测试加载 WAV 文件"""
    # 创建测试 WAV
    sample_rate = 44100
    duration = 0.1  # 100ms
    data = np.sin(2 * np.pi * 440 * np.linspace(0, duration, int(sample_rate * duration)))
    data = np.column_stack([data, data])

    audio = AudioData(data=data.astype(np.float32), sample_rate=sample_rate, channels=2, dtype=np.float32)

    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        tmp_path = f.name

    try:
        AudioIO.save_wav(tmp_path, audio)
        loaded = AudioIO.load_wav(tmp_path)
        assert loaded.sample_rate == sample_rate
        assert loaded.channels == 2
        np.testing.assert_allclose(loaded.data, audio.data, rtol=0.01)
    finally:
        os.unlink(tmp_path)
```

**Step 2: Run test to verify it fails**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_audio_io.py -v`
Expected: FAIL

**Step 3: Write implementation**

```python
# audiotool/audio/io.py
import numpy as np
from scipy.io import wavfile
from audiotool.models.audio import AudioData

class AudioIO:
    """音频文件读写"""

    @staticmethod
    def load_wav(path: str) -> AudioData:
        """加载 WAV 文件"""
        sample_rate, data = wavfile.read(path)
        # 转换为 float32
        if data.dtype != np.float32:
            data = data.astype(np.float32)
            if data.dtype == np.int16:
                data /= 32768.0
            elif data.dtype == np.int32:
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
    def load_pcm(path: str, sample_rate: int, channels: int, dtype: np.dtype) -> AudioData:
        """加载 PCM 文件"""
        data = np.fromfile(path, dtype=dtype)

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
```

**Step 4: Run test to verify it passes**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_audio_io.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add audiotool/audio/io.py tests/test_audio_io.py
git commit -m "feat: add AudioIO for file I/O"
```

---

## Task 4: AudioProcessor 音频处理

**Files:**
- Create: `audiotool/audio/processor.py`
- Test: `tests/test_processor.py`

**Step 1: Write the failing test**

```python
# tests/test_processor.py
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
```

**Step 2: Run test to verify it fails**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_processor.py -v`
Expected: FAIL

**Step 3: Write implementation**

```python
# audiotool/audio/processor.py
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
```

**Step 4: Run test to verify it passes**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_processor.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add audiotool/audio/processor.py tests/test_processor.py
git commit -m "feat: add AudioProcessor with all effects"
```

---

## Task 5: AudioPlayer 播放引擎

**Files:**
- Create: `audiotool/audio/player.py`
- Test: `tests/test_player.py`

**Step 1: Write the failing test**

```python
# tests/test_player.py
import pytest
import numpy as np
import sounddevice as sd
from audiotool.audio.player import AudioPlayer
from audiotool.models.audio import AudioData

def test_player_creation():
    """测试播放器创建"""
    data = np.random.randn(44100, 2).astype(np.float32) * 0.1
    audio = AudioData(data=data, sample_rate=44100, channels=2, dtype=np.float32)
    player = AudioPlayer(audio)
    assert player.sample_rate == 44100
    assert player.channels == 2
```

**Step 2: Run test to verify it fails**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_player.py -v`
Expected: FAIL

**Step 3: Write implementation (without actual playback for testing)**

```python
# audiotool/audio/player.py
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
        return self._is_playing

    def get_position(self) -> float:
        """获取当前播放位置(秒)"""
        return self._position / self.sample_rate

    def set_position_callback(self, callback: Callable):
        """设置位置更新回调"""
        self._on_position_update = callback
```

**Step 4: Run test to verify it passes**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_player.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add audiotool/audio/player.py tests/test_player.py
git commit -m "feat: add AudioPlayer playback engine"
```

---

## Task 6: WaveformWidget 波形显示组件

**Files:**
- Create: `audiotool/widgets/waveform_widget.py`

**Step 1: Write basic widget code**

```python
# audiotool/widgets/waveform_widget.py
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
                ch_data = data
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
```

**Step 2: Commit**

```bash
git add audiotool/widgets/waveform_widget.py
git commit -m "feat: add WaveformWidget for audio visualization"
```

---

## Task 7: PCM 参数选择对话框

**Files:**
- Create: `audiotool/utils/pcm_params.py`

**Step 1: Write dialog code**

```python
# audiotool/utils/pcm_params.py
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton
from PyQt6.QtCore import Qt
import numpy as np

class PCMParamsDialog(QDialog):
    """PCM 文件参数选择对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PCM 参数选择")
        self.setModal(True)

        layout = QVBoxLayout()

        # 采样率
        sample_rate_layout = QHBoxLayout()
        sample_rate_layout.addWidget(QLabel("采样率:"))
        self.sample_rate_combo = QComboBox()
        self.sample_rate_combo.addItems(["8000", "16000", "44100", "48000"])
        self.sample_rate_combo.setCurrentText("44100")
        sample_rate_layout.addWidget(self.sample_rate_combo)
        layout.addLayout(sample_rate_layout)

        # 声道数
        channels_layout = QHBoxLayout()
        channels_layout.addWidget(QLabel("声道数:"))
        self.channels_combo = QComboBox()
        self.channels_combo.addItems(["1 (单声道)", "2 (立体声)"])
        self.channels_combo.setCurrentIndex(1)
        channels_layout.addWidget(self.channels_combo)
        layout.addLayout(channels_layout)

        # 采样精度
        dtype_layout = QHBoxLayout()
        dtype_layout.addWidget(QLabel("采样精度:"))
        self.dtype_combo = QComboBox()
        self.dtype_combo.addItems(["int8", "int16", "int24", "int32"])
        self.dtype_combo.setCurrentText("int16")
        dtype_layout.addWidget(self.dtype_combo)
        layout.addLayout(dtype_layout)

        # 按钮
        button_layout = QHBoxLayout()
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def get_params(self):
        """获取参数"""
        sample_rate = int(self.sample_rate_combo.currentText())
        channels = self.channels_combo.currentIndex() + 1

        dtype_str = self.dtype_combo.currentText()
        dtype_map = {
            "int8": np.int8,
            "int16": np.int16,
            "int24": np.int32,  # numpy 不支持 int24，用 int32
            "int32": np.int32
        }
        dtype = dtype_map[dtype_str]

        return sample_rate, channels, dtype
```

**Step 2: Commit**

```bash
git add audiotool/utils/pcm_params.py
git commit -m "feat: add PCMParamsDialog for PCM loading"
```

---

## Task 8: AudioController 控制器

**Files:**
- Create: `audiotool/controllers/audio_controller.py`

**Step 1: Write controller code**

```python
# audiotool/controllers/audio_controller.py
from audiotool.models.audio import AudioData
from audiotool.audio.player import AudioPlayer
from audiotool.audio.processor import AudioProcessor
from audiotool.audio.io import AudioIO
from typing import Optional, Callable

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
```

**Step 2: Commit**

```bash
git add audiotool/controllers/audio_controller.py
git commit -m "feat: add AudioController"
```

---

## Task 9: 主窗口 UI

**Files:**
- Create: `audiotool/views/main_window.py`
- Create: `audiotool/main.py`

**Step 1: Write main window code**

```python
# audiotool/views/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QMenuBar, QMenu,
    QFileDialog, QMessageBox, QGroupBox, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction
from audiotool.widgets.waveform_widget import WaveformWidget
from audiotool.controllers.audio_controller import AudioController
from audiotool.audio.io import AudioIO
from audiotool.utils.pcm_params import PCMParamsDialog
from audiotool.models.audio import AudioData
import numpy as np

class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.controller = AudioController()
        self.setup_ui()
        self.setup_connections()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_position)
        self.update_timer.start(30)  # 30ms 更新

    def setup_ui(self):
        """设置 UI"""
        self.setWindowTitle("AudioTool - 音频处理工具")
        self.setGeometry(100, 100, 900, 600)

        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 菜单栏
        self._create_menu()

        # 波形显示
        self.waveform = WaveformWidget()
        layout.addWidget(self.waveform, 1)

        # 时间显示
        self.time_label = QLabel("00:00.000 / 00:00.000")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time_label)

        # 播放控制
        self._create_playback_controls(layout)

        # 效果控制
        self._create_effects_controls(layout)

    def _create_menu(self):
        """创建菜单"""
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件")

        open_wav_action = QAction("打开 WAV...", self)
        open_wav_action.triggered.connect(self.open_wav)
        file_menu.addAction(open_wav_action)

        open_pcm_action = QAction("打开 PCM...", self)
        open_pcm_action.triggered.connect(self.open_pcm)
        file_menu.addAction(open_pcm_action)

        file_menu.addSeparator()

        save_wav_action = QAction("保存 WAV...", self)
        save_wav_action.triggered.connect(self.save_wav)
        file_menu.addAction(save_wav_action)

        save_pcm_action = QAction("保存 PCM...", self)
        save_pcm_action.triggered.connect(self.save_pcm)
        file_menu.addAction(save_pcm_action)

        file_menu.addSeparator()

        reset_action = QAction("重置音频", self)
        reset_action.triggered.connect(self.reset_audio)
        file_menu.addAction(reset_action)

    def _create_playback_controls(self, layout):
        """创建播放控制"""
        controls = QHBoxLayout()

        self.play_btn = QPushButton("播放")
        self.pause_btn = QPushButton("暂停")
        self.stop_btn = QPushButton("停止")

        controls.addWidget(self.play_btn)
        controls.addWidget(self.pause_btn)
        controls.addWidget(self.stop_btn)
        controls.addStretch()

        layout.addLayout(controls)

    def _create_effects_controls(self, layout):
        """创建效果控制"""
        effects = QHBoxLayout()

        # 音量
        volume_group = QGroupBox("音量")
        volume_layout = QVBoxLayout()
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 200)
        self.volume_slider.setValue(100)
        self.volume_label = QLabel("100%")
        volume_layout.addWidget(self.volume_slider)
        volume_layout.addWidget(self.volume_label)
        volume_group.setLayout(volume_layout)
        effects.addWidget(volume_group)

        # 速度
        speed_group = QGroupBox("速度")
        speed_layout = QVBoxLayout()
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(25, 200)
        self.speed_slider.setValue(100)
        self.speed_label = QLabel("1.0x")
        speed_layout.addWidget(self.speed_slider)
        speed_layout.addWidget(self.speed_label)
        speed_group.setLayout(speed_layout)
        effects.addWidget(speed_group)

        # 噪声
        noise_group = QGroupBox("噪声")
        noise_layout = QVBoxLayout()
        self.noise_slider = QSlider(Qt.Orientation.Horizontal)
        self.noise_slider.setRange(0, 10)
        self.noise_slider.setValue(1)
        self.noise_label = QLabel("1%")
        noise_layout.addWidget(self.noise_slider)
        noise_layout.addWidget(self.noise_label)
        noise_group.setLayout(noise_layout)
        effects.addWidget(noise_group)

        # 低通滤波
        lowpass_group = QGroupBox("低通滤波")
        lowpass_layout = QVBoxLayout()
        self.lowpass_slider = QSlider(Qt.Orientation.Horizontal)
        self.lowpass_slider.setRange(100, 20000)
        self.lowpass_slider.setValue(1000)
        self.lowpass_label = QLabel("1000Hz")
        lowpass_layout.addWidget(self.lowpass_slider)
        lowpass_layout.addWidget(self.lowpass_label)
        lowpass_group.setLayout(lowpass_layout)
        effects.addWidget(lowpass_group)

        # 淡入淡出
        fade_group = QGroupBox("淡入淡出")
        fade_layout = QHBoxLayout()

        fade_in_layout = QVBoxLayout()
        fade_in_layout.addWidget(QLabel("淡入"))
        self.fade_in_slider = QSlider(Qt.Orientation.Horizontal)
        self.fade_in_slider.setRange(0, 50)
        self.fade_in_slider.setValue(10)
        self.fade_in_label = QLabel("1.0s")
        fade_in_layout.addWidget(self.fade_in_slider)
        fade_in_layout.addWidget(self.fade_in_label)
        fade_layout.addLayout(fade_in_layout)

        fade_out_layout = QVBoxLayout()
        fade_out_layout.addWidget(QLabel("淡出"))
        self.fade_out_slider = QSlider(Qt.Orientation.Horizontal)
        self.fade_out_slider.setRange(0, 50)
        self.fade_out_slider.setValue(10)
        self.fade_out_label = QLabel("1.0s")
        fade_out_layout.addWidget(self.fade_out_slider)
        fade_out_layout.addWidget(self.fade_out_label)
        fade_layout.addLayout(fade_out_layout)

        fade_group.setLayout(fade_layout)
        effects.addWidget(fade_group)

        # 按钮效果
        button_group = QGroupBox("效果")
        button_layout = QHBoxLayout()

        self.reverse_btn = QPushButton("反转")
        self.normalize_btn = QPushButton("标准化")

        button_layout.addWidget(self.reverse_btn)
        button_layout.addWidget(self.normalize_btn)
        button_group.setLayout(button_layout)
        effects.addWidget(button_group)

        layout.addLayout(effects)

    def setup_connections(self):
        """连接信号"""
        # 播放控制
        self.play_btn.clicked.connect(self.play)
        self.pause_btn.clicked.connect(self.pause)
        self.stop_btn.clicked.connect(self.stop)

        # 波形点击
        self.waveform.position_changed.connect(self.seek)

        # 效果控制
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        self.speed_slider.valueChanged.connect(self.on_speed_changed)
        self.noise_slider.valueChanged.connect(self.on_noise_changed)
        self.lowpass_slider.valueChanged.connect(self.on_lowpass_changed)
        self.fade_in_slider.valueChanged.connect(self.on_fade_in_changed)
        self.fade_out_slider.valueChanged.connect(self.on_fade_out_changed)

        self.reverse_btn.clicked.connect(self.on_reverse)
        self.normalize_btn.clicked.connect(self.on_normalize)

    def open_wav(self):
        """打开 WAV"""
        path, _ = QFileDialog.getOpenFileName(
            self, "打开 WAV", "", "WAV 文件 (*.wav)"
        )
        if path:
            try:
                audio = AudioIO.load_wav(path)
                self.controller.load_audio(audio)
                self.waveform.set_audio_data(self.controller.audio_data)
                self.controller.set_position_callback(self.on_position_update)
                self.update_time_label()
            except Exception as e:
                QMessageBox.critical(self, "错误", f"无法加载文件: {e}")

    def open_pcm(self):
        """打开 PCM"""
        path, _ = QFileDialog.getOpenFileName(
            self, "打开 PCM", "", "PCM 文件 (*.pcm *.raw)"
        )
        if path:
            dialog = PCMParamsDialog(self)
            if dialog.exec():
                sample_rate, channels, dtype = dialog.get_params()
                try:
                    audio = AudioIO.load_pcm(path, sample_rate, channels, dtype)
                    self.controller.load_audio(audio)
                    self.waveform.set_audio_data(self.controller.audio_data)
                    self.controller.set_position_callback(self.on_position_update)
                    self.update_time_label()
                except Exception as e:
                    QMessageBox.critical(self, "错误", f"无法加载文件: {e}")

    def save_wav(self):
        """保存 WAV"""
        if not self.controller.audio_data:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "保存 WAV", "", "WAV 文件 (*.wav)"
        )
        if path:
            try:
                self.controller.save_wav(path)
                QMessageBox.information(self, "成功", "文件已保存")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"无法保存文件: {e}")

    def save_pcm(self):
        """保存 PCM"""
        if not self.controller.audio_data:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "保存 PCM", "", "PCM 文件 (*.pcm)"
        )
        if path:
            try:
                self.controller.save_pcm(path)
                QMessageBox.information(self, "成功", "文件已保存")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"无法保存文件: {e}")

    def reset_audio(self):
        """重置音频"""
        self.controller.reset()
        self.waveform.set_audio_data(self.controller.audio_data)
        self.update_time_label()

    def play(self):
        """播放"""
        self.controller.play()

    def pause(self):
        """暂停"""
        self.controller.pause()

    def stop(self):
        """停止"""
        self.controller.stop()
        self.waveform.set_playback_position(0)

    def seek(self, position: float):
        """跳转"""
        self.controller.seek(position)

    def update_position(self):
        """更新播放位置"""
        if self.controller.is_playing():
            pos = self.controller.get_position()
            self.waveform.set_playback_position(pos)
            self.update_time_label()

    def on_position_update(self, position: float):
        """位置更新回调"""
        self.waveform.set_playback_position(position)
        self.update_time_label()

    def update_time_label(self):
        """更新时间显示"""
        pos = self.controller.get_position()
        dur = self.controller.get_duration()

        pos_str = self._format_time(pos)
        dur_str = self._format_time(dur)

        self.time_label.setText(f"{pos_str} / {dur_str}")

    def _format_time(self, seconds: float) -> str:
        """格式化时间 mm:ss.ms"""
        ms = int((seconds % 1) * 1000)
        secs = int(seconds)
        mins = secs // 60
        secs = secs % 60
        return f"{mins:02d}:{secs:02d}.{ms:03d}"

    # 效果回调
    def on_volume_changed(self, value: int):
        """音量改变"""
        self.volume_label.setText(f"{value}%")
        gain = value / 100.0
        self.controller.adjust_volume(gain)
        self.waveform.update()

    def on_speed_changed(self, value: int):
        """速度改变"""
        speed = value / 100.0
        self.speed_label.setText(f"{speed:.1f}x")
        self.controller.change_speed(speed)
        self.waveform.set_audio_data(self.controller.audio_data)
        self.update_time_label()

    def on_noise_changed(self, value: int):
        """噪声改变"""
        self.noise_label.setText(f"{value}%")
        self.controller.add_noise(value / 100.0)
        self.waveform.update()

    def on_lowpass_changed(self, value: int):
        """低通滤波改变"""
        self.lowpass_label.setText(f"{value}Hz")
        self.controller.lowpass_filter(value)
        self.waveform.update()

    def on_fade_in_changed(self, value: int):
        """淡入改变"""
        duration = value / 10.0
        self.fade_in_label.setText(f"{duration:.1f}s")
        self.controller.fade_in(duration)
        self.waveform.update()

    def on_fade_out_changed(self, value: int):
        """淡出改变"""
        duration = value / 10.0
        self.fade_out_label.setText(f"{duration:.1f}s")
        self.controller.fade_out(duration)
        self.waveform.update()

    def on_reverse(self):
        """反转"""
        self.controller.reverse()
        self.waveform.update()

    def on_normalize(self):
        """标准化"""
        self.controller.normalize()
        self.waveform.update()
```

```python
# audiotool/main.py
import sys
from PyQt6.QtWidgets import QApplication
from audiotool.views.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

**Step 2: Commit**

```bash
git add audiotool/views/main_window.py audiotool/main.py
git commit -m "feat: add MainWindow and main entry point"
```

---

## Task 10: 集成测试

**Files:**
- Test: `tests/test_integration.py`

**Step 1: Write integration test**

```python
# tests/test_integration.py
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
```

**Step 2: Run test**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest tests/test_integration.py -v`

**Step 3: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration test"
```

---

## Task 11: 最终验证

**Step 1: 运行所有测试**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && pytest -v`

**Step 2: 手动启动应用测试**

Run: `cd /d/tech/ai/github/audiotool/.worktrees/dev && python -m audiotool.main`

验证:
1. 打开 WAV/PCM 文件
2. 播放/暂停/停止
3. 波形显示和播放指针
4. 所有效果控制

**Step 3: 提交**

```bash
git add -A
git commit -m "feat: complete audiotool application"
```

---

**Plan complete and saved to `docs/plans/2026-02-28-audiotool-plan.md`**

**Two execution options:**

1. **Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

2. **Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

Which approach?
