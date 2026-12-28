<img src="icons/icon.png" width="112" alt="">

# YouTube Downloader

Paste a link, get one MP4 with sound, up to 4K, in your Downloads folder. Runs on Mac and Windows.

**Website:** [zany-downloader.vercel.app](https://zany-downloader.vercel.app)

It opens in its own small window. A short Python file does the work behind it, on your own computer.
[yt-dlp](https://github.com/yt-dlp/yt-dlp) does the downloading and [ffmpeg](https://ffmpeg.org) joins the
video and the audio without re-encoding, so no quality is lost.

## Install

**Mac** (needs [Homebrew](https://brew.sh)):

```bash
git clone https://github.com/ZANYANBU/youtube-downloader.git
cd youtube-downloader
./install-mac.sh
```

Then open **YouTube Downloader** from Spotlight.

**Windows** (needs [Python 3](https://python.org) and winget):

```powershell
git clone https://github.com/ZANYANBU/youtube-downloader.git
cd youtube-downloader
powershell -ExecutionPolicy Bypass -File install-windows.ps1
```

Then open **YouTube Downloader** from the Desktop.

## Good to know

- 4K files use the VP9 format. If your player shows no picture, use [VLC](https://www.videolan.org).
- You can close the window during a download: it finishes in the background.
- Nothing outside your computer can reach the app.
- If downloads stop working, YouTube has probably changed something. Update yt-dlp with `brew upgrade yt-dlp` or
  `winget upgrade yt-dlp.yt-dlp`.
- Only download videos you have the right to download, and follow YouTube's terms and your local law.

## Licence

[MIT](LICENSE)
