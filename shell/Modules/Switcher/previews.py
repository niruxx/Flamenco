"""Niri window thumbnails via ext-image-copy-capture-v1.

One short-lived Wayland connection serves all visible cards. Buffers are
anonymous and frames travel only over the shell's private stdout pipe.
"""
import array
import base64
import io
import json
import mmap
import os
import select
import socket
import struct
import sys
import time

from PIL import Image


def words(*values):
    return struct.pack(f"={len(values)}I", *values)


def string(data):
    size, = struct.unpack_from("=I", data)
    return data[4:3 + size].decode(errors="replace")


class Display:
    # Only version 1 of these interfaces is needed. Opcodes below follow the
    # Wayland core, ext-foreign-toplevel-list and ext-image-* protocol XML.
    interfaces = ("wl_shm", "ext_foreign_toplevel_list_v1",
                  "ext_foreign_toplevel_image_capture_source_manager_v1",
                  "ext_image_copy_capture_manager_v1")

    def __init__(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
        self.pending = b""
        self.next_id = 3
        self.released = []
        self.globals = {}
        self.windows = {}
        self.streams = {}
        self.wanted = []
        self.send(1, 1, words(2))  # wl_display.get_registry

    def new_id(self):
        if self.released:
            return self.released.pop()
        self.next_id += 1
        return self.next_id - 1

    def send(self, obj, opcode, data=b"", fd=None):
        message = words(obj, ((8 + len(data)) << 16) | opcode) + data
        ancillary = [] if fd is None else [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [fd]))]
        sent = self.sock.sendmsg([message], ancillary)
        if sent < len(message):
            self.sock.sendall(message[sent:])

    def dispatch(self):
        chunk = self.sock.recv(65536)
        if not chunk:
            raise EOFError
        self.pending += chunk
        while len(self.pending) >= 8:
            obj, header = struct.unpack_from("=II", self.pending)
            size = header >> 16
            if size < 8 or size % 4:
                raise OSError("invalid Wayland event size")
            if len(self.pending) < size:
                break
            data, self.pending = self.pending[8:size], self.pending[size:]
            op = header & 65535
            if obj == 1:
                if op == 0:
                    raise OSError(string(data[8:]))
                self.released.append(int.from_bytes(data, sys.byteorder))
            elif obj == 2 and op == 0:
                interface = string(data[4:])
                if interface in self.interfaces:
                    ident = self.new_id()
                    self.globals[interface] = ident
                    self.send(2, 0, data[:-4] + words(1, ident))  # registry.bind
            elif obj == self.globals.get(self.interfaces[1]) and op == 0:
                self.windows[int.from_bytes(data, sys.byteorder)] = ["", ""]
            elif obj in self.windows:
                if op == 0:
                    del self.windows[obj]
                    self.send(obj, 0)
                elif op in (2, 3):
                    self.windows[obj][3 - op] = string(data)
            elif obj in self.streams:
                self.streams[obj].event(self, obj, op, data)

    def sync(self):
        if len(self.globals) != len(self.interfaces):
            return
        active = {s.session: s for s in self.streams.values()}
        keep = set()
        for key, app, title, rank in self.wanted:
            matches = [h for h, pair in self.windows.items() if pair == [app, title]]
            if rank < 0 or rank >= len(matches):
                continue
            handle = matches[rank]
            stream = next((s for s in active.values() if s.handle == handle and s.key == key), None)
            if stream is None:
                stream = Stream(self, handle, key)
            keep.add(stream.session)
        for session, stream in active.items():
            if session not in keep:
                stream.close(self)


class Stream:
    def __init__(self, display, handle, key):
        self.handle, self.key = handle, key
        source = display.new_id()
        self.session = display.new_id()
        self.frame = self.buffer = self.memory = None
        self.due = None
        self.size = None
        self.formats = set()
        display.streams[self.session] = self
        display.send(display.globals[display.interfaces[2]], 0, words(source, handle))
        display.send(display.globals[display.interfaces[3]], 0, words(self.session, source, 0))
        display.send(source, 0)

    def release(self, display):
        if self.buffer:
            display.send(self.buffer, 0)
            self.memory.close()
            self.memory = self.buffer = None

    def close(self, display):
        if self.frame:
            display.send(self.frame, 0)
            del display.streams[self.frame]
        self.release(display)
        display.send(self.session, 1)
        del display.streams[self.session]

    def request(self, display):
        self.due = None
        if not self.size or not self.formats:
            return
        w, h = self.size
        length = w * h * 4
        if not w or not h or length > 128 * 1024 * 1024:
            return
        first = not self.buffer
        if first:
            fd = os.memfd_create("flamenco-preview")
            try:
                os.ftruncate(fd, length)
                self.memory = mmap.mmap(fd, length)
                pool = display.new_id()
                display.send(display.globals["wl_shm"], 0, words(pool, length), fd)
            finally:
                os.close(fd)
            self.buffer = display.new_id()
            display.send(pool, 0, words(self.buffer, 0, w, h, w * 4, min(self.formats)))
            display.send(pool, 1)
        self.frame = display.new_id()
        display.streams[self.frame] = self
        display.send(self.session, 0, words(self.frame))
        display.send(self.frame, 1, words(self.buffer))
        if first:
            display.send(self.frame, 2, words(0, 0, w, h))
        display.send(self.frame, 3)

    def event(self, display, obj, op, data):
        if obj == self.session:
            if op == 0:
                self.size = struct.unpack("=II", data)
            elif op == 1:
                fmt, = struct.unpack("=I", data)
                if fmt in (0, 1):  # ARGB8888, XRGB8888
                    self.formats.add(fmt)
            elif op == 4:
                self.release(display)
                if not self.frame:
                    self.due = 0
            elif op == 5:
                self.due = None
        elif op in (3, 4):  # frame.ready / failed
            display.send(obj, 0)
            del display.streams[obj]
            self.frame = None
            if op == 3 and self.memory:
                self.publish()
            elif op == 4 and data != words(1):
                return
            self.due = time.monotonic() + 0.10

    def publish(self):
        w, h = self.size
        ratio = min(1, 560 / w, 360 / h)
        # Sample before swapping BGR channels to avoid copying full-size buffers.
        raw = Image.frombuffer("RGBA", self.size, self.memory, "raw", "RGBA", 0, 1)
        small = raw.resize((max(1, round(w * ratio)), max(1, round(h * ratio))), Image.Resampling.NEAREST)
        b, g, r, _ = small.split()
        jpeg = io.BytesIO()
        Image.merge("RGB", (r, g, b)).save(jpeg, "JPEG", quality=82)
        print(self.key, base64.b64encode(jpeg.getvalue()).decode(), flush=True)


def main():
    display = Display()
    pending = b""
    while True:
        waiting = [s for s in display.streams.values() if s.due is not None]
        timeout = max(0, min(s.due for s in waiting) - time.monotonic()) if waiting else None
        ready, _, _ = select.select([display.sock, 0], [], [], timeout)
        if 0 in ready:
            chunk = os.read(0, 65536)
            if not chunk:
                return
            pending += chunk
            while b"\n" in pending:
                line, pending = pending.split(b"\n", 1)
                display.wanted = json.loads(line)
        if display.sock in ready:
            display.dispatch()
        display.sync()
        for stream in waiting:
            if stream.session in display.streams and stream.due is not None and stream.due <= time.monotonic():
                stream.request(display)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, BrokenPipeError, ConnectionResetError):
        pass
