import json
import sys
import threading

from PySide6.QtGui import QFont
from fastapi import FastAPI, UploadFile, File, Form
from PySide6.QtCore import QTimer, Qt, QObject, Signal
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QGridLayout,
    QPlainTextEdit,
    QLineEdit,
    QFrame,
    QSizePolicy,
)
import uvicorn
from pydantic import BaseModel
from time import sleep


class Bridge(QObject):
  neuer_text = Signal(str)

bridge = Bridge()

INPUT: str = ""
NEEDINPUT: bool = True

qssforqplaintexteditscroller="""
QPlainTextEdit {
    background-color: #191a1c;
    color: #e4e6eb;
    border: 1px solid #2a2c30;
    border-radius: 6px;
    padding: 6px;
    selection-background-color: #365880;
    selection-color: #ffffff;
    border-bottom-left-radius: 0px;
    border-bottom-right-radius: 0px;
    margin: 0px;
}
/* Vertical Scrollbar */
QPlainTextEdit QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 4px 2px 4px 0px;
}

QPlainTextEdit QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.16);
    min-height: 28px;
    border-radius: 4px;
}

QPlainTextEdit QScrollBar::handle:vertical:hover {
    background: rgba(255, 255, 255, 0.30);
}

QPlainTextEdit QScrollBar::handle:vertical:pressed {
    background: rgba(255, 255, 255, 0.45);
}

/* Horizontal Scrollbar */
QPlainTextEdit QScrollBar:horizontal {
    background: transparent;
    height: 10px;
    margin: 0px 4px 2px 4px;
}

QPlainTextEdit QScrollBar::handle:horizontal {
    background: rgba(255, 255, 255, 0.16);
    min-width: 28px;
    border-radius: 4px;
}

QPlainTextEdit QScrollBar::handle:horizontal:hover {
    background: rgba(255, 255, 255, 0.30);
}

QPlainTextEdit QScrollBar::handle:horizontal:pressed {
    background: rgba(255, 255, 255, 0.45);
}

/* Hide arrow buttons and track backgrounds */
QPlainTextEdit QScrollBar::add-line:vertical,
QPlainTextEdit QScrollBar::sub-line:vertical,
QPlainTextEdit QScrollBar::add-line:horizontal,
QPlainTextEdit QScrollBar::sub-line:horizontal {
    width: 0px;
    height: 0px;
    background: none;
}

QPlainTextEdit QScrollBar::add-page:vertical,
QPlainTextEdit QScrollBar::sub-page:vertical,
QPlainTextEdit QScrollBar::add-page:horizontal,
QPlainTextEdit QScrollBar::sub-page:horizontal {
    background: none;
}

/* Match bottom-right corner when both scrollbars appear */
QPlainTextEdit QAbstractScrollArea::corner {
    background: #191a1c;
}
"""
CALLEDID = "cl.none"
CHECKS = 0
backend = FastAPI()
CHECKEDSESSION = False
with open("config.json", "r") as f:
  config = json.load(f)


class Main(QMainWindow):

  def __init__(self):
    super().__init__()
    self.setWindowTitle("Callois")

    # 1. Create the QStackedWidget to hold multiple "windows"/pages
    self.stack = QStackedWidget()
    self.setCentralWidget(self.stack)

    # 2. Build both pages and add them to the stack
    self.menu_page = self.create_menu_page()
    self.session_page = self.create_session_page()

    bridge.neuer_text.connect(self.setConsoleText)


    self.stack.addWidget(self.menu_page)  # Index 0
    self.stack.addWidget(self.session_page)  # Index 1

  def setConsoleText(self, text):
    self.console.setPlainText(text)

    QTimer.singleShot(0, lambda: self.console.verticalScrollBar().setValue(
        self.console.verticalScrollBar().maximum()
    ))



  def create_menu_page(self):
    page = QWidget()
    layout: QGridLayout = QGridLayout(page)
    layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)

    for item in config["items"]:
      btn = QPushButton(item["label"])
      btn.setFixedSize(200, 200)
      # Pass both the ID and Label so the next screen can display it
      btn.clicked.connect(
          lambda checked=False, i=item: self.open_session(i["id"], i["label"])
      )
      layout.addWidget(btn)

    return page



  def on_enter(self):
    global INPUT
    text = self.line_edit.text()
    if NEEDINPUT:
      INPUT = text
      self.line_edit.clear()
  def create_session_page(self):
    page = QWidget()
    layout = QVBoxLayout(page)

    self.line_edit = QLineEdit()
    self.line_edit.returnPressed.connect(self.on_enter)
    self.status_label = QLabel("Loading...")
    back_btn = QPushButton("End Session / Back")
    back_btn.clicked.connect(self.close_session)
    self.console = QPlainTextEdit()
    self.console.setReadOnly(True)
    self.console.setFrameShape(QFrame.Shape.NoFrame)
    self.console.setContentsMargins(0, 0, 0, 0)
    self.line_edit.setFrame(False)
    self.console.setStyleSheet(qssforqplaintexteditscroller)
    self.console.setFont("Jetbrains Mono")
    self.console.setFixedHeight(400)
    self.console.hide()
    self.line_edit.setStyleSheet("""
        background-color: #191a1c;
        color: #e4e6eb;
        border: 1px solid #2a2c30;
        border-top: 0px;
        border-radius: 0px;
        border-bottom-left-radius: 6px;
        border-bottom-right-radius: 6px;
        padding: 3px;
        selection-background-color: #365880;
        selection-color: #ffffff;
    """)
    self.line_edit.setFont("Jetbrains Mono")
    self.line_edit.hide()

    # erst unsichtbar
    self.terminal = QFrame()
    self.terminal.setSizePolicy(
      QSizePolicy.Policy.Expanding,
      QSizePolicy.Policy.Fixed
    )


    self.terminal_layout = QVBoxLayout(self.terminal)
    self.terminal_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

    self.terminal_layout.setSpacing(0)
    self.terminal_layout.setContentsMargins(0, 0, 0, 0)

    self.terminal_layout.addWidget(self.console)
    self.terminal_layout.addWidget(self.line_edit)

    layout.addWidget(self.terminal)
    layout.addWidget(self.status_label)
    layout.addWidget(back_btn)
    return page

  def open_session(self, call_id, label):
    global CALLEDID
    CALLEDID = call_id

    self.status_label.setText(f"Waiting for Connection to {label}...")
    self.stack.setCurrentIndex(1)

    # Timer erstellen, der alle 100 ms prüft, ob CHECKEDSESSION True ist
    self.check_timer = QTimer(self)
    self.check_timer.timeout.connect(self.check_connection)
    self.check_timer.start(100)

  def check_connection(self):
    global CHECKS, CHECKEDSESSION
    if CHECKEDSESSION and CHECKS == 0:
      # Timer anhalten, sobald verbunden
      self.status_label.setText("Connected")
      CHECKS = 1
      self.status_label.setText("Waiting for Console Session")
      CHECKEDSESSION = False
    if CHECKEDSESSION and CHECKS == 1:
      self.check_timer.stop()
      self.status_label.setText("Connected")


      # wird gezeigt sobald konsolen text da ist
      self.line_edit.show()
      self.console.show()
      self.console.appendPlainText(console_stuff.decode("utf-8"))


  def close_session(self):
    global CALLEDID, CHECKEDSESSION, CHECKS, connected_identity, console_stuff
    CALLEDID = "cl.none"
    connected_identity = "cl.none"
    console_stuff = ""
    CHECKEDSESSION = False
    CHECKS = 0
    self.console.hide()
    self.line_edit.hide()
    # Switch back to the menu page (Index 0)
    self.stack.setCurrentIndex(0)


# -----------------------------------------------------------------------------------------------------
# FastAPI Backend
# -----------------------------------------------------------------------------------------------------

connected_identity = "cl.none"
console_stuff = ""

@backend.get("/called")
def called():
  return CALLEDID


class CallRequest(BaseModel):
  id: str
  identity: str


@backend.post("/call")
def call(data: CallRequest):
  global CHECKEDSESSION, connected_identity

  if data.id == CALLEDID:
    connected_identity = data.identity
    CHECKEDSESSION = True
    return {"status": "connected"}
  return {"status": "mismatch"}

@backend.post("/log")
def log(
        log: UploadFile = File(alias="callois.log"),
        identity: str = Form(),
):
    global console_stuff

    if identity != connected_identity:
      return 403, {"status": "not_right_identity"}

    log = log.file.read()

    bridge.neuer_text.emit(log.decode("utf-8"))

    return {"ok": True}

@backend.get("/eingabe")
def eingabe():
  global NEEDINPUT, INPUT
  NEEDINPUT = True
  if INPUT != "":
    old = INPUT
    INPUT = ""
    return old
  return 204
@backend.post("/post")
def empfangen(
    log: UploadFile = File(alias="callois.log"),
    identity: str = Form(),
):
    global CHECKEDSESSION, console_stuff
    if identity != connected_identity:
      return 403, {"status": "not_right_identity"}
    console_stuff = log.file.read()

    # .file = normal file, no await
    CHECKEDSESSION = True
    return {"ok": True}

def start_api():
  uvicorn.run(
      backend, host=config["host"], port=config["port"], log_level="warning"
  )


if __name__ == "__main__":
  threading.Thread(target=start_api, daemon=True).start()

  app = QApplication(sys.argv)
  window = Main()
  window.setMinimumSize(500, 600)
  window.show()
  sys.exit(app.exec())

