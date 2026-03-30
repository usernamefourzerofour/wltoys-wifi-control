import time

import keyboard

from .protocol import WLtoys6407Protocol


class KeyboardController:
    """Keyboard input layer for the WLtoys 6407 controller."""

    def __init__(self, car: WLtoys6407Protocol):
        self.car = car

        # Software-side helpers
        self.steering_limit_percent = 100
        self.throttle_limit_percent = 100

        # Protocol-supported steering trim
        self.steering_trim_value = 128

        # App-like throttle center shift
        self.throttle_trim_offset = 0

    @staticmethod
    def apply_limit(value: int, center: int = 128, limit_percent: int = 100) -> int:
        offset = value - center
        scaled = int(offset * limit_percent / 100.0)
        return max(0, min(255, center + scaled))

    def print_help(self) -> None:
        print()
        print("Video:")
        print(f"  {self.car.rtsp_url}")
        print()
        print("Car functions:")
        print("  Up/Down    = throttle")
        print("  Left/Right = steering")
        print("  T / G      = steering trim right / left")
        print("  I / K      = throttle trim up / down")
        print()
        print("Software helpers:")
        print("  R / F      = steering limit up / down")
        print("  E / D      = throttle limit up / down")
        print()
        print("Other:")
        print("  X          = print current state")
        print("  Q          = quit")
        print()

    def update_from_keyboard(self) -> bool:
        raw_steer = 128
        raw_throttle = 128

        if keyboard.is_pressed("up"):
            raw_throttle = 255
        elif keyboard.is_pressed("down"):
            raw_throttle = 0

        if keyboard.is_pressed("left"):
            raw_steer = 0
        elif keyboard.is_pressed("right"):
            raw_steer = 255

        if keyboard.is_pressed("r"):
            self.steering_limit_percent = min(100, self.steering_limit_percent + 5)
            print(f"Steering limit (software): {self.steering_limit_percent}%")
            time.sleep(0.12)

        if keyboard.is_pressed("f"):
            self.steering_limit_percent = max(10, self.steering_limit_percent - 5)
            print(f"Steering limit (software): {self.steering_limit_percent}%")
            time.sleep(0.12)

        if keyboard.is_pressed("e"):
            self.throttle_limit_percent = min(100, self.throttle_limit_percent + 5)
            print(f"Throttle limit (software): {self.throttle_limit_percent}%")
            time.sleep(0.12)

        if keyboard.is_pressed("d"):
            self.throttle_limit_percent = max(10, self.throttle_limit_percent - 5)
            print(f"Throttle limit (software): {self.throttle_limit_percent}%")
            time.sleep(0.12)

        if keyboard.is_pressed("t"):
            self.steering_trim_value = min(255, self.steering_trim_value + 2)
            print(f"Steering trim: {self.steering_trim_value}")
            time.sleep(0.08)

        if keyboard.is_pressed("g"):
            self.steering_trim_value = max(0, self.steering_trim_value - 2)
            print(f"Steering trim: {self.steering_trim_value}")
            time.sleep(0.08)

        if keyboard.is_pressed("i"):
            self.throttle_trim_offset = min(127, self.throttle_trim_offset + 2)
            print(f"Throttle trim offset: {self.throttle_trim_offset:+d}")
            time.sleep(0.08)

        if keyboard.is_pressed("k"):
            self.throttle_trim_offset = max(-128, self.throttle_trim_offset - 2)
            print(f"Throttle trim offset: {self.throttle_trim_offset:+d}")
            time.sleep(0.08)

        steer = self.apply_limit(raw_steer, center=128, limit_percent=self.steering_limit_percent)
        throttle = self.apply_limit(raw_throttle, center=128, limit_percent=self.throttle_limit_percent)
        throttle = self.car.clamp_byte(throttle + self.throttle_trim_offset)

        self.car.set_control_state(
            steer=steer,
            throttle=throttle,
            steering_trim=self.steering_trim_value,
        )

        if keyboard.is_pressed("x"):
            self.print_status()
            time.sleep(0.15)

        if keyboard.is_pressed("q"):
            return False

        return True

    def print_status(self) -> None:
        state = self.car.get_debug_state()

        print()
        print("=== STATUS ===")
        print(f"RTSP: {self.car.rtsp_url}")
        print(f"Steering trim        : {self.steering_trim_value}")
        print(f"Throttle trim offset : {self.throttle_trim_offset:+d}")
        print(
            f"Steering limit       : {self.steering_limit_percent}% | "
            f"Throttle limit: {self.throttle_limit_percent}%"
        )
        print(
            f"Current sent         : steer={state['steer']} "
            f"throttle={state['throttle']} "
            f"steering_trim={state['steering_trim']}"
        )
        print(f"Packet               : {state['packet_hex']}")
        print("==============")
        print()
