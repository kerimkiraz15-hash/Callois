import json
import sys
import threading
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
)
import uvicorn
from pydantic import BaseModel
from time import sleep


class Bridge(QObject):
  neuer_text = Signal(str)


bridge = Bridge()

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

    bridge.neuer_text.connect(self.console.setPlainText)

    self.stack.addWidget(self.menu_page)  # Index 0
    self.stack.addWidget(self.session_page)  # Index 1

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

  def create_session_page(self):
    page = QWidget()
    layout = QVBoxLayout(page)

    self.status_label = QLabel("Loading...")
    back_btn = QPushButton("End Session / Back")
    back_btn.clicked.connect(self.close_session)
    self.console = QPlainTextEdit()
    self.console.setReadOnly(True)
    self.console.setStyleSheet("background: black; color: lime;")
    self.console.hide()  # erst unsichtbar

    layout.addWidget(self.console)
    layout.addWidget(self.status_label)
    layout.addWidget(back_btn)
    return page

  def open_session(self, call_id, label):
    global CALLEDID
    CALLEDID = call_id

    self.status_label.setText(f"Warte auf Verbindung: {label}...")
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
      sleep(1)
      CHECKS = 1
      self.status_label.setText("Waiting for Console Session")
      CHECKEDSESSION = False
    if CHECKEDSESSION and CHECKS == 1:
      self.check_timer.stop()
      self.status_label.setText("Connected")
      self.console.show()
      print(console_stuff)
      self.console.appendPlainText(console_stuff.decode("utf-8"))


  def close_session(self):
    global CALLEDID
    CALLEDID = "cl.none"

    # Switch back to the menu page (Index 0)
    self.stack.setCurrentIndex(0)


# -----------------------------------------------------------------------------------------------------
# FastAPI Backend
# -----------------------------------------------------------------------------------------------------

connected_identity = "cl.none"
console_stuff = ""

@backend.get("/called")
def called():
  print("got called")
  return CALLEDID


class CallRequest(BaseModel):
  id: str
  identity: str


@backend.post("/call")
def call(data: CallRequest):
  global CHECKEDSESSION, connected_identity

  print("got call: ", data)
  if data.id == CALLEDID:
    connected_identity = data.identity
    CHECKEDSESSION = True
    print("now loading the files")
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
  window.setMinimumSize(800, 800)
  window.show()
  sys.exit(app.exec())

