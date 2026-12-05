# WebcamShare

Share your camera with a link. One sharer, one viewer, peer-to-peer WebRTC with
manually exchanged connection keys. No backend.

## Layout

- `index.html` — the entire app: HTML, CSS and JS in one file.
- `serve.py` — local dev server only; not part of the app.

## Run

```
python3 serve.py          # https://<lan-ip>:8737/ (self-signed cert in .cert/)
python3 serve.py --http   # plain HTTP; camera works on localhost only
python3 serve.py 9001     # another port
```

HTTPS is the default because camera and clipboard APIs need a secure context,
so plain HTTP over the LAN cannot share a camera. Do not use port 8080.

## Rules

- Vanilla JS and native browser APIs. No frameworks, no build step, minimal dependencies.
- No signaling server, TURN/relay, database, accounts, analytics, audio, chat or recording.
- Signaling is a manual SDP offer/answer exchange with non-trickle ICE: wait for
  ICE gathering to finish, then encode the full SDP into the key.
- Keys are self-contained: compact SDP → `CompressionStream` → Base64URL without
  padding, single line. The offer key travels in the URL fragment (`#...`).
- Inputs accept either a full URL or a raw key.
- STUN only. All video goes directly between the two browsers.
- The viewer must never call `getUserMedia`.
- Switch cameras with `RTCRtpSender.replaceTrack` so the connection stays up.
- On stop/disconnect, stop all tracks and close the peer connection.
- Must work in Chrome, Firefox and Safari, desktop and mobile.

## Testing

No test suite. Open the app in two browsers or devices and run the full
share → view → response key → connected flow. Record any browser or network
limitations found in the "Limitations" section below.

## How keys work

A key is not a compressed SDP. `parseSdp` extracts only what differs per session
(ICE ufrag/pwd, DTLS fingerprint, VP8/RTX payload types, four header-extension
ids, SSRCs, UDP candidates), `pack` writes it as binary, and the other side
rebuilds a VP8-only SDP with `buildSdp`. Result: roughly 160-210 characters
instead of 1200+ for a deflated full SDP. Deflate is still tried and kept only
if it is smaller. Any change to `pack`/`unpack` must bump `VERSION`.

## Limitations

Tested headless on Linux with fake cameras: Chrome and Firefox, all four
sharer/viewer pairings, same machine. Safari, mobile browsers and real
cross-network (NAT) connections are untested.

- No TURN: peers behind symmetric NAT or strict firewalls cannot connect.
- Response keys expire. The viewer's browser starts trying to reach the sharer
  the moment the key is created. Chrome keeps trying (pasting after 75s worked);
  Firefox gives up after about 10-25s and cannot recover (Mozilla bug 1647289,
  WONTFIX). Holding back the sharer's candidates does not help. The viewer shows
  a countdown (60s, 20s on Firefox); when it ends the connection is left open
  and the viewer only gets a warning plus a "Create a new key" button. If a
  stale key is pasted, the sharer sees "That response key did not work" and
  must start sharing again (a peer connection accepts only one answer).
- A sharing link is spent once any response key is pasted, even if that
  connect fails. Re-offering to accept a second answer was tested and rejected:
  Firefox refuses it (correctly, per spec) and Chrome accepts it unreliably.
- The sharing link itself did not expire in tests (75s) while the page stays open.
- VP8 only. Keys rebuild a fixed VP8 (+RTX) SDP, so H.264-only devices fail.
- Viewers have no camera permission, so browsers hide their local IP behind an
  mDNS `.local` name. Same-network connections then depend on the viewer
  reaching the sharer first, or on the sharer's browser resolving mDNS.
- ICE gathering stops 600ms after the first public (srflx) address instead of
  waiting for completion, because VPN/IPv6 interfaces without a STUN reply
  otherwise stall it for the full 5s timeout.
- Each network interface (Docker, VPN, IPv6) adds a candidate and 7-19 bytes to the key.
- A hang-up is detected through the DTLS transport closing (instant). If the
  other side just loses network, it takes about 20s to show as disconnected.
- The self-signed dev certificate triggers a browser warning on each device.
