import time
import callois
import threading

our = callois.call("cl.mckls", "klsmc.kerulois.me.sixa")

def start_api():
    our.run()

threading.Thread(target=start_api, daemon=True).start()

while True:
    print("WAS GEHT ICH SEH DIHC IN 10 SEKUNDEN!")
    time.sleep(10)
