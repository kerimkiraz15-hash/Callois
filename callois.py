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
    print("Callois Isnt Imported.")
    sys.exit(0)
else:
    print("Callois Module was Imported.")

class call:
    def __init__(self, callid, identity=None):
        self.identity = identity
        if identity is None:
            print("Warning! Identity is None and can cause issues! An Identity is an must have for an ssh session exchange!")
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

        WaitingForSession = True
        while WaitingForSession:
            try:
                r = requests.get(f"http://127.0.0.1:8000/called")

                print("tried, reesponse: ", r.status_code, r.text)
                print(str(r.json()))
                print(str(self.callid))
                print(str(r.json()) == str(self.callid))
                if str(r.json()) == str(self.callid):
                    print("We are on the line.")
                    r = requests.post(f"http://127.0.0.1:8000/call", json={"id": self.callid, "identity": self.identity})
                    if r.json()["status"] == "connected":
                        WaitingForSession = False
            except requests.exceptions.ConnectionError:
                print("Host Offline")
            wait(3)

        r = requests.post(f"http://127.0.0.1:8000/post", files={"callois.log": open("callois.log", "rb")}, data={"identity": self.identity})
        print(r.status_code)
        print(r.text)



