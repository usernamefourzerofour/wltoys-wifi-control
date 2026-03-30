import socket
import threading
import time


class WLtoys6407Protocol:
    """Low-level protocol layer for the WLtoys 6407 Wi-Fi car."""

    def __init__(self, ip: str = "172.16.11.1", ctrl_port: int = 23458, sess_port: int = 23459):
        self.ip = ip
        self.ctrl_port = ctrl_port
        self.sess_port = sess_port
        self.rtsp_url = f"rtsp://{self.ip}/live/ch00_1"

        self.sess_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sess_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sess_sock.bind(("", 23459))
        self.sess_sock.settimeout(0.2)

        self.ctrl_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.ctrl_sock.bind(("", 0))
        self.ctrl_sock.settimeout(0.2)

        self.connect_packet = bytes.fromhex("a88a210006000000010000000000")
        self.keepalive_packet = bytes.fromhex("a88a200008000000010002000000d204")

        self._heartbeat_running = False
        self._heartbeat_thread = None

        self._control_running = False
        self._control_thread = None

        self._steer = 128
        self._throttle = 128
        self._steering_trim = 128

        self._lock = threading.Lock()

    @staticmethod
    def clamp_byte(value: int) -> int:
        return max(0, min(255, int(value)))

    def _send_session(self, data: bytes) -> None:
        self.sess_sock.sendto(data, (self.ip, self.sess_port))

    def _send_control(self, data: bytes) -> None:
        self.ctrl_sock.sendto(data, (self.ip, self.ctrl_port))

    def _recv_session_replies(self, duration: float = 0.5):
        start_time = time.time()
        replies = []
        while time.time() - start_time < duration:
            try:
                data, addr = self.sess_sock.recvfrom(2048)
                replies.append((addr, data))
            except socket.timeout:
                pass
        return replies

    def build_control_packet(
        self,
        steer: int = 128,
        throttle: int = 128,
        steering_trim: int = 128,
    ) -> bytes:
        """
        Control packet format:

        CA 47 D5 00 00 00 00 00 66 steer throttle steering_trim 00 00 checksum 99
        """
        steer = self.clamp_byte(steer)
        throttle = self.clamp_byte(throttle)
        steering_trim = self.clamp_byte(steering_trim)

        checksum = steer ^ throttle ^ steering_trim

        return bytes([
            0xCA, 0x47, 0xD5, 0x00,
            0x00, 0x00, 0x00, 0x00,
            0x66, steer, throttle, steering_trim,
            0x00, 0x00, checksum & 0xFF, 0x99,
        ])

    def connect(self, print_replies: bool = True) -> None:
        print(f"Session local port: {self.sess_sock.getsockname()[1]}")
        print(f"Control local port: {self.ctrl_sock.getsockname()[1]}")
        print(f"RTSP video feed: {self.rtsp_url}")

        self._send_session(self.connect_packet)
        time.sleep(0.05)
        self._send_session(self.keepalive_packet)

        if print_replies:
            replies = self._recv_session_replies(0.5)
            if not replies:
                print("No session replies received")
            for addr, data in replies:
                print(f"RX {addr}: {data.hex()}")

        self.start_heartbeat()
        self.start_control_stream()

    def disconnect(self, print_replies: bool = True) -> None:
        self.set_neutral()
        time.sleep(0.2)

        self.stop_control_stream()
        self.stop_heartbeat()

        self._send_session(self.connect_packet)

        if print_replies:
            replies = self._recv_session_replies(0.7)
            if not replies:
                print("No session replies received")
            for addr, data in replies:
                print(f"RX {addr}: {data.hex()}")

    def close(self) -> None:
        self.sess_sock.close()
        self.ctrl_sock.close()

    def start_heartbeat(self) -> None:
        if self._heartbeat_running:
            return
        self._heartbeat_running = True
        self._heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()

    def stop_heartbeat(self) -> None:
        self._heartbeat_running = False
        if self._heartbeat_thread is not None:
            self._heartbeat_thread.join(timeout=1.5)
            self._heartbeat_thread = None

    def _heartbeat_loop(self) -> None:
        while self._heartbeat_running:
            self._send_session(self.keepalive_packet)
            time.sleep(1.0)

    def start_control_stream(self) -> None:
        if self._control_running:
            return
        self._control_running = True
        self._control_thread = threading.Thread(target=self._control_loop, daemon=True)
        self._control_thread.start()

    def stop_control_stream(self) -> None:
        self._control_running = False
        if self._control_thread is not None:
            self._control_thread.join(timeout=1.0)
            self._control_thread = None

    def _control_loop(self) -> None:
        while self._control_running:
            with self._lock:
                packet = self.build_control_packet(
                    steer=self._steer,
                    throttle=self._throttle,
                    steering_trim=self._steering_trim,
                )
            self._send_control(packet)
            time.sleep(0.05)

    def set_control_state(
        self,
        steer: int = 128,
        throttle: int = 128,
        steering_trim: int | None = None,
    ) -> None:
        with self._lock:
            self._steer = self.clamp_byte(steer)
            self._throttle = self.clamp_byte(throttle)
            if steering_trim is not None:
                self._steering_trim = self.clamp_byte(steering_trim)

    def set_neutral(self) -> None:
        self.set_control_state(128, 128)

    def get_debug_state(self) -> dict:
        with self._lock:
            packet = self.build_control_packet(
                steer=self._steer,
                throttle=self._throttle,
                steering_trim=self._steering_trim,
            )
            return {
                "steer": self._steer,
                "throttle": self._throttle,
                "steering_trim": self._steering_trim,
                "packet_hex": packet.hex(" "),
            }
