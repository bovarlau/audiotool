from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QCheckBox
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
        self.sample_rate_combo.setCurrentText("8000")
        sample_rate_layout.addWidget(self.sample_rate_combo)
        layout.addLayout(sample_rate_layout)

        # 声道数
        channels_layout = QHBoxLayout()
        channels_layout.addWidget(QLabel("声道数:"))
        self.channels_combo = QComboBox()
        self.channels_combo.addItems(["1 (单声道)", "2 (立体声)"])
        self.channels_combo.setCurrentIndex(0)
        channels_layout.addWidget(self.channels_combo)
        layout.addLayout(channels_layout)

        # 采样精度
        dtype_layout = QHBoxLayout()
        dtype_layout.addWidget(QLabel("采样精度:"))
        self.dtype_combo = QComboBox()
        self.dtype_combo.addItems(["int8 (PCM)", "int16", "int24", "int32", "μ-law (PCMU)"])
        self.dtype_combo.setCurrentText("μ-law (PCMU)")
        dtype_layout.addWidget(self.dtype_combo)
        layout.addLayout(dtype_layout)

        # mu-Law 提示
        self.mu_law_hint = QLabel("提示: μ-law (PCMU) 通常用于 8kHz 采样率")
        layout.addWidget(self.mu_law_hint)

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
        is_mu_law = "μ-law" in dtype_str or "PCMU" in dtype_str

        dtype_map = {
            "int8 (PCM)": np.int8,
            "int16": np.int16,
            "int24": np.int32,  # numpy 不支持 int24，用 int32
            "int32": np.int32,
            "μ-law (PCMU)": np.uint8  # mu-Law 使用 uint8
        }
        dtype = dtype_map[dtype_str]

        return sample_rate, channels, dtype, is_mu_law
