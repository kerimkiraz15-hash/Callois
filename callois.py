import sys
import requests
from time import sleep as wait
import sys

with open("callois.log", "w") as f:
    f.write("Callois v0.1")
class Imagine:
    def write(self, text):
        with open("callois.log", "a", encoding="utf-8") as f:
            f.write(text)   # ohne \n, das macht print selbst
        sys.__stdout__.write(text)

    def flush(self):
        pass   # Datei ist nach "with" schon zu

sys.stdout = Imagine()

if __name__ == '__main__':
    print("[Callois] Callois Isnt Imported.")
    sys.exit(0)
else:
    print("[Callois] Callois Module was Imported.")

class call:
    def __init__(self, callid, identity=None):
        self.identity = identity
        if identity is None:
            print("\033[93mWarning! Identity is None and cant let the callois module connect.\033[0m")
        self.callid = str(callid)
        self.called = False
    def call(self):
        self.called = True
        return self.callid
    def __repr__(self):
        return '{"Callid": self.callid, "Description": f"calloismodule;{self.callid}"}'
    def __str__(self) -> str:
        return f"Callois Module: {self.callid}"

    def run(self):
        self.WaitForSession()

    def WaitForSession(self):
        global new_log
        WaitingForSession = True
        while WaitingForSession:
            try:
                r = requests.get(f"http://127.0.0.1:8000/called")

                if str(r.json()) == str(self.callid):
                    print("[Callois] We are on the line.")
                    r = requests.post(f"http://127.0.0.1:8000/call", json={"id": self.callid, "identity": self.identity})
                    if r.json()["status"] == "connected":
                        WaitingForSession = False
            except requests.exceptions.ConnectionError:
                print("[Callois] Host Offline")
            wait(3)

        r = requests.post(f"http://127.0.0.1:8000/post", files={"callois.log": open("callois.log", "rb")}, data={"identity": self.identity})

        InSession = True
        old_log = open("callois.log", "r").read()

        while InSession:
            try:
                r = requests.get(f"http://127.0.0.1:8000/called")

                if str(r.json()) == str(self.callid):
                    r = requests.post(f"http://127.0.0.1:8000/call", json={"id": self.callid, "identity": self.identity})
                    if r.json()["status"] == "mismatch":
                        InSession = False

                    new_log = open("callois.log", "r").read()

                    if old_log != new_log:
                        requests.post(f"http://127.0.0.1:8000/log", files={"callois.log": open("callois.log", "rb")},
                                      data={"identity": self.identity})
                        old_log = new_log
            except requests.exceptions.ConnectionError:
                print("[Callois] Host Offline")
                InSession = False


            wait(5)

        print("[Callois] Fell of.")

        self.run()




