import threading
from jerry.assistant import Jerry
from jerry.hud import JerryHUD

def main():
    hud = JerryHUD()
    jerry = Jerry()

    threading.Thread(target=jerry.run_voice, daemon=True).start()
    hud.run()

if __name__ == "__main__":
    main()