import threading
from jerry.assistant import Jerry
from jerry.hud import JerryHUD


def main():
    hud = JerryHUD()
    jerry = Jerry(hud=hud)

    def handle_chat(message):
        threading.Thread(
            target=jerry.handle_chat_message,
            args=(message,),
            daemon=True
        ).start()

    hud.set_send_handler(handle_chat)
    threading.Thread(target=jerry.run_voice, daemon=True).start()
    hud.run()


if __name__ == "__main__":
    main()
