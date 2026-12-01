#!/usr/bin/env python3
"""Automated test suite for all 7 Discord voice auto-detection scenarios."""

import asyncio
import json
import os
import shutil
import subprocess
import tempfile
import websockets

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(REPO_DIR, "vesktop-voice-controls")
TEST_PORT = 16463
TEST_APP_ID = "com.vesktop.VoiceOverlayTest"
TEST_STATE_DIR = tempfile.mkdtemp(prefix="vvc_auto_test_")
with open(os.path.join(TEST_STATE_DIR, "token.txt"), "w", encoding="utf-8") as f:
    f.write("test-token-123")

ENV = os.environ.copy()
ENV["VESKTOP_RPC_PORTS"] = str(TEST_PORT)
ENV["VESKTOP_OVERLAY_APP_ID"] = TEST_APP_ID
ENV["VESKTOP_OVERLAY_STATE_DIR"] = TEST_STATE_DIR


def cli(*args):
    out = subprocess.check_output([BIN, *args], env=ENV, text=True).strip()
    return json.loads(out) if args == ("--status",) and out else out


class MockDiscordRpc:
    def __init__(self):
        self.ws = None
        self.server = None
        self.current_channel = None
        self.connected_evt = asyncio.Event()

    def channel_payload(self, cid):
        if not cid:
            return None
        return {
            "id": cid,
            "name": f"Room-{cid}",
            "voice_states": [
                {
                    "nick": "Tester",
                    "mute": False,
                    "voice_state": {
                        "mute": False,
                        "deaf": False,
                        "self_mute": False,
                        "self_deaf": False,
                        "suppress": False,
                    },
                    "user": {"id": "111", "username": "tester", "global_name": "Tester", "avatar": None},
                }
            ],
        }

    async def handler(self, ws):
        self.ws = ws
        await ws.send(json.dumps({"cmd": "DISPATCH", "evt": "READY", "data": {"v": 1}, "nonce": None}))
        self.connected_evt.set()
        try:
            async for raw in ws:
                msg = json.loads(raw)
                cmd = msg.get("cmd")
                nonce = msg.get("nonce")
                if cmd == "AUTHENTICATE":
                    await ws.send(json.dumps({
                        "cmd": "AUTHENTICATE",
                        "data": {"user": {"id": "111", "username": "tester"}},
                        "evt": None,
                        "nonce": nonce,
                    }))
                elif cmd == "GET_VOICE_SETTINGS":
                    await ws.send(json.dumps({
                        "cmd": "GET_VOICE_SETTINGS",
                        "data": {"mute": False, "deaf": False},
                        "evt": None,
                        "nonce": nonce,
                    }))
                elif cmd == "GET_SELECTED_VOICE_CHANNEL":
                    await ws.send(json.dumps({
                        "cmd": "GET_SELECTED_VOICE_CHANNEL",
                        "data": self.channel_payload(self.current_channel),
                        "evt": None,
                        "nonce": nonce,
                    }))
                elif cmd in ("SUBSCRIBE", "UNSUBSCRIBE"):
                    await ws.send(json.dumps({
                        "cmd": cmd,
                        "data": {"evt": msg.get("evt")},
                        "evt": None,
                        "nonce": nonce,
                    }))
        except Exception:
            pass
        finally:
            if self.ws is ws:
                self.ws = None

    async def start(self):
        self.connected_evt.clear()
        self.server = await websockets.serve(self.handler, "127.0.0.1", TEST_PORT)

    async def stop(self):
        if self.ws:
            await self.ws.close()
            self.ws = None
        if self.server:
            self.server.close()
            await self.server.wait_closed()
            self.server = None

    async def select_channel(self, cid):
        self.current_channel = cid
        if self.ws:
            await self.ws.send(json.dumps({
                "cmd": "DISPATCH",
                "evt": "VOICE_CHANNEL_SELECT",
                "data": {"channel_id": cid},
                "nonce": None,
            }))


async def run_tests():
    proc = subprocess.Popen([BIN], env=ENV)
    try:
        await asyncio.sleep(1.5)

        s1 = cli("--status")
        print("1. Discord closed:", s1["connected"], s1["in_voice"], s1["visible"], "auto=", s1["auto_mode"])
        assert not s1["connected"] and not s1["in_voice"] and not s1["visible"] and s1["auto_mode"]

        rpc = MockDiscordRpc()
        await rpc.start()
        await asyncio.wait_for(rpc.connected_evt.wait(), timeout=6)
        for _ in range(20):
            s2 = cli("--status")
            if s2["connected"]:
                break
            await asyncio.sleep(0.1)
        print("2. Discord open, no voice:", s2["connected"], s2["in_voice"], s2["visible"])
        assert s2["connected"] and not s2["in_voice"] and not s2["visible"]

        await rpc.select_channel("vc1")
        await asyncio.sleep(0.4)
        s3 = cli("--status")
        print("3. Joined vc1:", s3["connected"], s3["channel_id"], s3["visible"])
        assert s3["in_voice"] and s3["channel_id"] == "vc1" and s3["visible"]

        await rpc.select_channel(None)
        await asyncio.sleep(0.08)
        await rpc.select_channel("vc2")
        await asyncio.sleep(0.4)
        s4 = cli("--status")
        print("4. Switched vc1->vc2:", s4["channel_id"], s4["visible"])
        assert s4["channel_id"] == "vc2" and s4["visible"]

        await rpc.select_channel(None)
        await asyncio.sleep(0.55)
        s5 = cli("--status")
        print("5. Left voice:", s5["in_voice"], s5["visible"])
        assert not s5["in_voice"] and not s5["visible"]

        await rpc.select_channel("vc2")
        await asyncio.sleep(0.4)
        assert cli("--status")["visible"] is True
        await rpc.stop()
        await asyncio.sleep(0.4)
        s6 = cli("--status")
        print("6. Discord closed unexpectedly:", s6["connected"], s6["in_voice"], s6["visible"])
        assert not s6["connected"] and not s6["in_voice"] and not s6["visible"]

        cli("--toggle-visible")
        await asyncio.sleep(0.2)
        s7a = cli("--status")
        cli("--auto-off")
        await asyncio.sleep(0.2)
        cli("--show")
        await asyncio.sleep(0.2)
        s7b = cli("--status")
        cli("--auto-on")
        await asyncio.sleep(0.2)
        s7c = cli("--status")
        print(
            "7. Manual & Auto toggle:",
            "manual_peek=", s7a["visible"],
            "auto_off_show=", (s7b["auto_mode"], s7b["visible"]),
            "auto_on_no_voice=", (s7c["auto_mode"], s7c["visible"]),
        )
        assert s7a["visible"] is True
        assert (s7b["auto_mode"], s7b["visible"]) == (False, True)
        assert (s7c["auto_mode"], s7c["visible"]) == (True, False)

        print("ALL 7 AUTO-DETECTION TESTS PASSED!")
    finally:
        try:
            cli("--quit")
        except Exception:
            proc.terminate()
        proc.wait(timeout=5)
        shutil.rmtree(TEST_STATE_DIR, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(run_tests())
