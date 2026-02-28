from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QMenuBar, QMenu,
    QFileDialog, QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction
from audiotool.widgets.waveform_widget import WaveformWidget
from audiotool.controllers.audio_controller import AudioController
from audiotool.audio.io import AudioIO
from audiotool.utils.pcm_params import PCMParamsDialog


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
                sample_rate, channels, dtype, is_mu_law = dialog.get_params()
                try:
                    audio = AudioIO.load_pcm(path, sample_rate, channels, dtype, is_mu_law)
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
        # Always update position, don't rely on is_playing check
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
