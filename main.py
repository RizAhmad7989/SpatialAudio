from __future__ import annotations

from SpatialAudio import SpatialAudio

import sys
from argparse import ArgumentParser, RawTextHelpFormatter

from PySide6.QtWidgets import (QApplication, QWidget)
from PySide6.QtGui import QGuiApplication
from PySide6.QtCore import (QCoreApplication, qVersion)


if __name__ == '__main__':
    app = QApplication(sys.argv)

    name = "Spatial Audio Test Application"
    QCoreApplication.setApplicationVersion(qVersion())
    QGuiApplication.setApplicationDisplayName(name)

    arg_parser = ArgumentParser(description=name, formatter_class=RawTextHelpFormatter)
    arg_parser.add_argument("file", help="File", nargs='?', type=str)

    options = arg_parser.parse_args()

    widget = SpatialAudio()
    widget.show()

    if options.file:
        widget.set_file(options.file)
    

    sys.exit(app.exec())