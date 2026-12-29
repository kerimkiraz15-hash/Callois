import time
import callois
import threading

our = callois.call("cl.mckls", "klsmc.kerulois.me.sixa", 8000, "http://127.0.0.1:")

def start_api():
    our.run()

threading.Thread(target=start_api, daemon=True).start()

well = input("Well:")
print(well)

goon = input("GOON")
print(goon)