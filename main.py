import time

from wltoys_wifi_control import KeyboardController, WLtoys6407Protocol


def main() -> None:
    car = WLtoys6407Protocol()
    controller = KeyboardController(car)

    try:
        print("Connecting to car...")
        car.connect(print_replies=True)
        controller.print_help()
        controller.print_status()

        while True:
            if not controller.update_from_keyboard():
                break
            time.sleep(0.02)

    finally:
        print("Stopping and disconnecting...")
        try:
            car.disconnect(print_replies=True)
        finally:
            car.close()


if __name__ == "__main__":
    main()
