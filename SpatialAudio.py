from __future__ import annotations

import math
import sys
from argparse import ArgumentParser, RawTextHelpFormatter

from PySide6.QtSpatialAudio import QAudioRoom, QAudioEngine, QAudioListener, QSpatialSound
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, 
                               QHBoxLayout, QLineEdit, QPushButton, QSlider, QWidget)
from PySide6.QtGui import QGuiApplication, QVector3D, QQuaternion
from PySide6.QtCore import (QCoreApplication, QPropertyAnimation, QStandardPaths, 
                            QUrl, Qt, qVersion, Slot)

class SpatialAudio(QWidget):
    def __init__(self):
        super().__init__()
        self.file_dialog = None
        self.setMinimumSize(400,300)
        form = QFormLayout(self)

        file_layout = QHBoxLayout()
        self.file_edit = QLineEdit()
        self.file_edit.setPlaceholderText("Audio File")
        file_layout.addWidget(self.file_edit)
        self.file_dialog_button = QPushButton("Choose...")
        file_layout.addWidget(self.file_dialog_button)
        form.addRow(file_layout)

        self.azimuth = QSlider(Qt.Orientation.Horizontal)
        self.azimuth.setRange(-180, 180)
        form.addRow("Azimuth (-180 - 180 degree):", self.azimuth)

        self.elevation = QSlider(Qt.Orientation.Horizontal)
        self.elevation.setRange(-90, 90)
        form.addRow("Elevation (-90 - 90 degree)", self.elevation)

        self.distance = QSlider(Qt.Orientation.Horizontal)
        self.distance.setRange(0, 1000)
        self.distance.setValue(100)
        form.addRow("Distance (0 - 10 meter):", self.distance)

        self.occlusion = QSlider(Qt.Orientation.Horizontal)
        self.occlusion.setRange(0, 400)
        form.addRow("Occlusion (0 - 4):", self.occlusion)

        self.room_dimension = QSlider(Qt.Orientation.Horizontal)
        self.room_dimension.setRange(0, 10000)
        self.room_dimension.setValue(1000)
        form.addRow("Room dimension (0 - 100 meter):", self.room_dimension)

        self.reverb_gain = QSlider(Qt.Orientation.Horizontal)
        self.reverb_gain.setRange(0, 500)
        self.reverb_gain.setValue(0)
        form.addRow("Reverb gain (0-5):", self.reverb_gain)

        self.reflection_gain = QSlider(Qt.Orientation.Horizontal)
        self.reflection_gain.setRange(0, 500)
        self.reflection_gain.setValue(0)
        form.addRow("Reflection gain (0-5):", self.reflection_gain)

        self.mode = QComboBox()
        self.mode.addItem("Surround", QAudioEngine.OutputMode.Surround)
        self.mode.addItem("Stereo", QAudioEngine.OutputMode.Stereo)
        self.mode.addItem("Headphone", QAudioEngine.OutputMode.Headphone)

        form.addRow("Output mode:", self.mode)

        self.animate_button = QCheckBox("Animate sound position")
        form.addRow(self.animate_button)

        self.file_edit.textChanged.connect(self.file_changed)
        self.file_dialog_button.clicked.connect(self.open_file_dialog)

        self.azimuth.valueChanged.connect(self.update_position)
        self.elevation.valueChanged.connect(self.update_position)
        self.distance.valueChanged.connect(self.update_position)
        self.occlusion.valueChanged.connect(self.new_occlusion)

        self.room_dimension.valueChanged.connect(self.update_room)
        self.reverb_gain.valueChanged.connect(self.update_room)
        self.reflection_gain.valueChanged.connect(self.update_room)

        self.mode.currentIndexChanged.connect(self.mode_changed)

        self.audio_engine = QAudioEngine()
        self.room = QAudioRoom(self.audio_engine)
        self.room.setWallMaterial(QAudioRoom.Wall.BackWall, QAudioRoom.Material.BrickBare)
        self.room.setWallMaterial(QAudioRoom.Wall.FrontWall, QAudioRoom.Material.BrickBare)
        self.room.setWallMaterial(QAudioRoom.Wall.LeftWall, QAudioRoom.Material.BrickBare)
        self.room.setWallMaterial(QAudioRoom.Wall.RightWall, QAudioRoom.Material.BrickBare)
        self.room.setWallMaterial(QAudioRoom.Wall.Floor, QAudioRoom.Material.Marble)
        self.room.setWallMaterial(QAudioRoom.Wall.Ceiling, QAudioRoom.Material.WoodCeiling)
        self.update_room()

        self.listener = QAudioListener(self.audio_engine)
        self.listener.setPosition(QVector3D())
        self.listener.setRotation(QQuaternion())
        self.audio_engine.start()

        self.sound = QSpatialSound(self.audio_engine)
        self.update_position

        self.animation = QPropertyAnimation(self.azimuth, b"value")
        self.animation.setDuration(10000)
        self.animation.setStartValue(-180)
        self.animation.setEndValue(180)
        self.animation.setLoopCount(-1)
        self.animate_button.toggled.connect(self.animate_changed)

    def set_file(self, file):
        self.file_edit.setText(file)

    def update_position(self):
        az = self.azimuth.value()/180. * math.pi
        el = self.elevation.value()/180. * math.pi
        d = self.distance.value()

        x = d * math.sin(az) * math.cos(el)
        y = d * math.sin(el)
        z = -d * math.cos(az) * math.cos(el)
        self.sound.setPosition(QVector3D(x,y,z))
    
    @Slot()
    def new_occlusion(self):
        self.sound.setOcclusionIntensity(self.occlusion.value() / 100.)
    
    @Slot()
    def mode_changed(self):
        self.audio_engine.setOutputMode(self.mode.currentData())
    
    @Slot(str)
    def file_changed(self, file):
        self.sound.setSource(QUrl.fromLocalFile(file))
        self.sound.setSize(5)
        self.sound.setLoops(QSpatialSound.Loops.Infinite)
    
    @Slot()
    def open_file_dialog(self):
        if not self.file_dialog:
            directory = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MusicLocation)
            self.file_dialog = QFileDialog(self, "Open Audio File", directory)
            self.file_dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
            mime_types = ["audio/mpeg", "audio/aac", "audio/x-ms-wma",
                          "audio/x-flag+ogg", "audio/x-wav"]
            self.file_dialog.setMimeTypeFilters(mime_types)
            self.file_dialog.selectMimeTypeFilter(mime_types[0])
        
        if self.file_dialog.exec() == QDialog.DialogCode.Accepted:
            self.file_edit.setText(self.file_dialog.selectedFiles()[0])
    
    @Slot()
    def update_room(self):
        dim = self.room_dimension.value()
        self.room.setDimensions(QVector3D(dim, dim, 400))
        self.room.setReflectionGain(float(self.reflection_gain.value())/ 100)
        self.room.setReverbGain(float(self.reverb_gain.value())/100)
    
    @Slot()
    def animate_changed(self):
        if self.animate_button.isChecked():
            self.animation.start()
        else:
            self.animation.stop()
    




