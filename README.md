# WebcamShare

Share your camera with a link.

**Try it: https://sareiodata.github.io/webcamshare/**

WebcamShare streams one person's camera to one viewer, directly between the two
browsers over WebRTC. There is no server, no account and nothing is uploaded:
the whole app is a single `index.html` file.

## How it works

1. The sharer opens their camera, clicks **Start sharing** and sends the link
   (or key, or QR code) to the viewer.
2. The viewer opens the link and gets a response key, which they send back.
3. The sharer pastes the response key and the video starts.

The two keys carry everything the browsers need to find each other, so no
signaling server is involved. You pass them along however you like: chat,
email, QR code.

## Good to know

- Video only. No audio, recording or chat.
- Send the response key back promptly. If it sits too long (about a minute,
  less in Firefox) it may stop working; start again with a new link.
- There is no relay server, so connections can fail between networks with
  strict firewalls.
- Tested in Chrome and Firefox on desktop. Safari and mobile browsers should
  work but are untested.

More detail on the key format and known limitations is in [AGENTS.md](AGENTS.md).

## Run locally

```
python3 serve.py
```

Serves the folder over HTTPS on port 8737 with a self-signed certificate, so
the camera also works from other devices on your network.

## License

[MIT](LICENSE)
