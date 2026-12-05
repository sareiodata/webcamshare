# WebcamShare

Share your camera with a link.

**Try it: https://sareiodata.github.io/webcamshare/**

WebcamShare streams one person's camera to one viewer, directly between the two
browsers over WebRTC. There is no server, no account and nothing is uploaded:
the whole app is a single `index.html` file.

## How it works

Side by side (for example two phones, one watching a 3D printer):

1. On the camera phone, open the page, tap **Share Camera**, then **Start
   sharing**. It shows a QR code.
2. Scan that code with the other phone: use its camera app, or open the page
   and tap **View Camera**, then **Scan QR Code**. Its page shows a QR code too.
3. Hold that code in front of the sharing camera. It connects by itself.

Not side by side: send the link (or key) instead, and have the viewer send
their response key back for you to paste.

The two codes carry everything the browsers need to find each other, so no
signaling server is involved.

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

[MIT](LICENSE). Includes [jsQR](https://github.com/cozmo/jsQR) (Apache 2.0) for reading QR codes.
