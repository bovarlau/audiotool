# AudioTool 设计文档

**项目**: AudioTool - 本地音频处理工具
**日期**: 2026-02-28
**状态**: 已批准

---

## 1. 项目概述

AudioTool 是一个本地音频处理工具，支持 WAV/PCM 格式的加载、保存、播放和实时波形显示，提供多种音频处理效果。

## 2. 功能需求

### 2.1 文件 I/O

| 功能 | 描述 |
|------|------|
| 加载 WAV | 使用 scipy.io.wavfile 读取 |
| 保存 WAV | 使用 scipy.io.wavfile 写入 |
| 加载 PCM | 需手动指定采样率、声道、采样精度 |
| 保存 PCM | 使用 numpy.tofile 写入原始数据 |

### 2.2 音频播放

| 功能 | 描述 |
|------|------|
| 播放 | 使用 sounddevice PlayCallback 逐块播放 |
| 暂停 | 停止回调，但不重置位置 |
| 停止 | 停止播放并重置位置到开头 |
| 播放指针 | 实时更新的垂直线指示当前位置 |
| 时间显示 | 格式: mm:ss.ms (精确到毫秒) |

### 2.3 波形显示

| 功能 | 描述 |
|------|------|
| 多通道 | 每个通道独立绘制，上下排列 |
| 缩放 | 自适应窗口宽度 |
| 指针 | 红色垂直线指示播放位置 |
| 颜色 | 通道1: 蓝色, 通道2: 绿色 |

### 2.4 音频处理效果

| 效果 | 参数 | 默认值 | 范围 |
|------|------|--------|------|
| 音量调节 | gain | 1.0 | 0-2.0 |
| 播放速度 | speed | 1.0 | 0.25-2.0 |
| 淡入 | fade_in | 1.0秒 | 0-5秒 |
| 淡出 | fade_out | 1.0秒 | 0-5秒 |
| 音频反转 | 无参数 | - | - |
| 标准化 | 无参数 | - | - |
| 添加噪声 | noise_level | 0.01 | 0-0.1 |
| 低通滤波 | cutoff | 1000Hz | 100-20000Hz |

## 3. 架构设计

```
audiotool/
├── main.py                 # 程序入口
├── models/
│   └── audio.py            # AudioData 模型类
├── views/
│   └── main_window.py      # 主窗口 UI
├── controllers/
│   └── audio_controller.py  # 音频控制逻辑
├── audio/
│   ├── player.py           # 播放引擎 (sounddevice)
│   ├── processor.py        # 音频处理效果
│   └── io.py               # 文件读写
├── widgets/
│   ├── waveform_widget.py   # 波形显示组件
│   └── control_panel.py    # 控制面板
└── utils/
    └── pcm_params.py       # PCM 参数选择对话框
```

## 4. 模块设计

### 4.1 models/audio.py

```python
class AudioData:
    data: np.ndarray       # 音频数据 (samples, channels)
    sample_rate: int       # 采样率
    channels: int         # 通道数
    dtype: np.dtype       # 数据类型
    duration: float       # 时长(秒)

    def __init__(self, ...): ...
    def get_channel(self, idx): ...  # 获取单个通道
    def set_data(self, data): ...
```

### 4.2 audio/player.py

```python
class AudioPlayer:
    def __init__(self, audio_data: AudioData): ...
    def play(self): ...
    def pause(self): ...
    def stop(self): ...
    def seek(self, position: float): ...  # 跳转到位置(秒)
    def set_speed(self, speed: float): ...
    def is_playing(self) -> bool: ...
    def get_position(self) -> float: ...  # 当前播放位置(秒)
```

使用 `sounddevice.Stream` 的回调模式实现流式播放，通过改变回调触发频率实现变速播放。

### 4.3 audio/processor.py

```python
class AudioProcessor:
    @staticmethod
    def adjust_volume(data: np.ndarray, gain: float) -> np.ndarray: ...
    @staticmethod
    def change_speed(data: np.ndarray, speed: float, sample_rate: int) -> np.ndarray: ...
    @staticmethod
    def fade_in(data: np.ndarray, duration: float, sample_rate: int) -> np.ndarray: ...
    @staticmethod
    def fade_out(data: np.ndarray, duration: float, sample_rate: int) -> np.ndarray: ...
    @staticmethod
    def reverse(data: np.ndarray) -> np.ndarray: ...
    @staticmethod
    def normalize(data: np.ndarray) -> np.ndarray: ...
    @staticmethod
    def add_noise(data: np.ndarray, level: float) -> np.ndarray: ...
    @staticmethod
    def lowpass_filter(data: np.ndarray, cutoff: float, sample_rate: int) -> np.ndarray: ...
```

### 4.4 audio/io.py

```python
class AudioIO:
    @staticmethod
    def load_wav(path: str) -> AudioData: ...
    @staticmethod
    def save_wav(path: str, audio: AudioData): ...
    @staticmethod
    def load_pcm(path: str, sample_rate: int, channels: int, dtype: np.dtype) -> AudioData: ...
    @staticmethod
    def save_pcm(path: str, audio: AudioData): ...
```

### 4.5 widgets/waveform_widget.py

使用 `QWidget` + `QPainter` 绘制波形:
- 绘制背景网格
- 绘制各通道波形 (使用 `drawPolyline`)
- 绘制播放位置指针 (红色垂直线)
- 支持鼠标点击跳转到指定位置

### 4.6 views/main_window.py

主窗口布局:
```
┌─────────────────────────────────────────────┐
│  菜单栏 (文件/帮助)                          │
├─────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────┐│
│  │         波形显示区域                      ││
│  │   (多通道波形 + 播放指针)                  ││
│  └─────────────────────────────────────────┘│
├─────────────────────────────────────────────┤
│  时间显示: 00:00.000 / 00:30.000            │
├─────────────────────────────────────────────┤
│  [播放] [暂停] [停止]  │ 音量: [────●───]  │
│  速度: [────●───]     │ 噪声: [────●───]   │
│  低通: [────●───]     │ 淡入: [─●──────]   │
│  淡出: [─●──────]     │ [反转] [标准化]     │
└─────────────────────────────────────────────┘
```

## 5. 关键实现细节

### 5.1 播放速度实现

sounddevice 不直接支持变速播放。通过重采样实现:
- 播放速度 2x = 1/2 重采样 → 数据量减半
- 播放速度 0.5x = 2x 重采样 → 数据量翻倍
- 使用 `scipy.signal.resample` 或手动插值

### 5.2 播放指针同步

使用 `QTimer` (约 30fps) 更新:
- 回调函数记录当前播放块的位置
- Timer 读取累积位置更新 UI
- 指针位置 = 累积样本数 / 采样率

### 5.3 PCM 参数选择

加载 PCM 时弹出对话框:
- 采样率: QComboBox [8000, 16000, 44100, 48000]
- 声道: QComboBox [1, 2]
- 精度: QComboBox [int8, int16, int24, int32]

## 6. 验收标准

1. ✅ 能加载和保存 WAV 文件
2. ✅ 能加载和保存 PCM 文件，参数选择正确
3. ✅ 播放/暂停/停止功能正常
4. ✅ 播放指针实时滑动，时间精确到毫秒
5. ✅ 双通道音频显示两个波形
6. ✅ 所有 7 种音频处理效果工作正常
7. ✅ UI 响应流畅，无明显卡顿

## 7. 技术栈

| 库 | 用途 |
|---|---|
| PyQt6 | GUI 框架 |
| sounddevice | 音频播放 |
| numpy | 音频数据处理 |
| scipy | 音频处理算法 (滤波/重采样) |

---

*本文档已批准，按照此设计实现。*
