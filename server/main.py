import asyncio
import json
import os
import mss
import numpy as np
from aiohttp import web
from aiortc import RTCPeerConnection, RTCSessionDescription, VideoStreamTrack
from av import VideoFrame
import vgamepad as vg

gamepad = vg.VX360Gamepad()
sct = mss.mss()
monitor = sct.monitors[1]


class ScreenTrack(VideoStreamTrack):
    async def recv(self):
        pts, time_base = await self.next_timestamp()
        img = np.array(sct.grab(monitor))
        frame = VideoFrame.from_ndarray(img[:, :, :3], format="bgr24")
        frame.pts = pts
        frame.time_base = time_base
        return frame


pcs = set()


async def offer(request):
    params = await request.json()
    offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])
    pc = RTCPeerConnection()
    pcs.add(pc)
    pc.addTrack(ScreenTrack())

    @pc.on("datachannel")
    def on_datachannel(channel):
        @channel.on("message")
        def on_message(message):
            data = json.loads(message)
            if data.get("type") == "btn":
                btn_map = {
                    "A": vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
                    "B": vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
                    "X": vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
                    "Y": vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
                }
                btn = btn_map.get(data["name"])
                if btn:
                    if data["pressed"]:
                        gamepad.press_button(button=btn)
                    else:
                        gamepad.release_button(button=btn)
                    gamepad.update()

    @pc.on("connectionstatechange")
    async def on_state_change():
        if pc.connectionState in ("failed", "closed"):
            await pc.close()
            pcs.discard(pc)

    await pc.setRemoteDescription(offer)
    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)
    return web.json_response({"sdp": pc.localDescription.sdp, "type": pc.localDescription.type})


@web.middleware
async def cors_middleware(request, handler):
    if request.method == "OPTIONS":
        resp = web.Response(status=200)
    else:
        resp = await handler(request)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


app = web.Application(middlewares=[cors_middleware])
app.router.add_post("/offer", offer)

web_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web"))
if os.path.isdir(web_dir):
    app.router.add_static("/", path=web_dir, name="web")

if __name__ == "__main__":
    print("Running on http://0.0.0.0:8080")
    web.run_app(app, host="0.0.0.0", port=8080)
