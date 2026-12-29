import sys
from unittest import result

import requests
from time import sleep as wait
import sys
import builtins
import threading


GotInputYet = False
PROMPT = False
SessionInput = ""
InSession = False
GOTRESULT = False
MANRESULT = ""

with open("callois.log", "w") as f:
    f.write("Callois v0.1")

def readline():
    global GOTRESULT, MANRESULT
    result = sys.stdin.readline()
    if result.endswith("\n"):
        result = result[:-1]

    GOTRESULT = True
    MANRESULT = result
    return result

def Dream(prompt=""):
    global PROMPT, GotInputYet
    PROMPT = True
    IsIt = False
    print(prompt, end="", flush=True)

    threading.Thread(target=readline).start()

    while not GotInputYet:
        if GOTRESULT:
            result = MANRESULT
            GotInputYet = True
            IsIt = True
        wait(0.1)
    if GotInputYet and not IsIt:
        result = SessionInput
        PROMPT = False

        wait(0.1)

    return result

class Imagine:
    def write(self, text):
        with open("callois.log", "a", encoding="utf-8") as f:
            f.write(text)   # ohne \n, das macht print selbst
        sys.__stdout__.write(text)

    def flush(self):
        pass   # Datei ist nach "with" schon zu

sys.stdout = Imagine()
builtins.input = Dream
if __name__ == '__main__':
    print("[Callois] Callois Isnt Imported.")
    sys.exit(0)
else:
    print("[Callois] Callois Module was Imported.")

class call:
    def __init__(self,
                 callid,
                 identity=None,
                 port: int = 8000,
                 ip: str = "",
                 ):
        """
        :type ip: str
        :type port: int
        """
        self.wholeip = str(ip+str(port))
        self.port = port
        self.ip = ip
        if self.ip == "":
            print("\033[93m[Callois] No ip provided.\033[0m")
        if self.port == 8000:
            print("[Callois] Default port was chosen or the port was not provided: Port is 8000.")
        self.identity = identity
        if identity is None:
            print("\033[93m[Callois] Warning! Identity is None and cant let the callois module connect.\033[0m")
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
        global GotInputYet, SessionInput
        WaitingForSession = True
        while WaitingForSession:
            try:
                r = requests.get(f"{self.wholeip}/called")

                if str(r.json()) == str(self.callid):
                    print("[Callois] We are on the line.")
                    r = requests.post(f"{self.wholeip}/call", json={"id": self.callid, "identity": self.identity})
                    if r.json()["status"] == "connected":
                        WaitingForSession = False
            except requests.exceptions.ConnectionError:
                print("[Callois] Host Offline")
            wait(3)

        r = requests.post(f"{self.wholeip}/post", files={"callois.log": open("callois.log", "rb")}, data={"identity": self.identity})

        InSession = True
        old_log = open("callois.log", "r").read()

        while InSession:
            try:
                if PROMPT:
                    try:
                        prompt = requests.get(f"{self.wholeip}/eingabe", json={"identity": self.identity})
                        if prompt.text != "204":
                            SessionInput = prompt.text
                            GotInputYet = True
                            SessionInput = ""
                            GotInputYet = False
                    except requests.exceptions.ConnectionError:
                        print("[Callois] Host Offline")


                r = requests.get(f"{self.wholeip}/called")

                if str(r.json()) == str(self.callid):
                    r = requests.post(f"{self.wholeip}/call", json={"id": self.callid, "identity": self.identity})
                    if r.json()["status"] == "mismatch":
                        InSession = False

                    new_log = open("callois.log", "r").read()

                    if old_log != new_log:
                        requests.post(f"{self.wholeip}/log", files={"callois.log": open("callois.log", "rb")},
                                      data={"identity": self.identity})
                        old_log = new_log
            except requests.exceptions.ConnectionError:
                print("[Callois] Host Offline")
                InSession = False


            wait(1)

        print("[Callois] Fell of.")

        self.run()




