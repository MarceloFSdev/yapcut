# YapCut

Leave notes on a video, at the exact moment that needs a change. Then hand the notes to your editor, or to the AI that is doing the editing.

**[Open YapCut](https://marcelofsdev.github.io/yapcut/)**

![YapCut with a video, a drawing on the picture, and notes on the timeline](screenshot.png)

It's free, there is no account, and your video is never uploaded. It opens inside your browser and stays on your computer.

## What it does

- Press **N** to add a note at this moment, or drag across the timeline to mark a part.
- Press **D** to draw on the picture, **B** for a box or **C** for a circle.
- Loop a part, slow it down, and move frame by frame.
- Add an SRT or VTT file to see the words under the sound, and to attach the spoken line to each note.
- Sort notes by category and use ready-made suggestions. Press **+** to add, rename or remove your own.
- Copy all notes as text, or download them as a file that someone else can open on the same video.

Press **?** in the app to show or hide the controls.

Notes are saved in your browser. Clearing the browser's data deletes them, so download the notes file if you need to keep them.

## Use it offline

[Download the project](https://github.com/MarceloFSdev/yapcut/archive/refs/heads/main.zip), unzip it, and double-click `index.html`. There is nothing to install.

## Use it with an AI editor

This saves the notes to a file next to the video, so Claude Code, Codex or a script can read them. It needs Python 3.8 or later.

```
python3 yapcut.py my-video.mp4
```

Notes go to `my-video.mp4.notes.json`:

```json
[
 {
  "id": "mc2x81k9f3a",
  "start": 5.0,
  "end": 8.0,
  "tag": "Music",
  "text": "Too loud",
  "status": "open"
 }
]
```

Your own categories and suggestions are kept in `~/.yapcut-tags.json`, so every video shares them.

Times are in seconds. After making a change, the AI can set `status` to `fixed` and add a `reply`. The page shows both within a few seconds, and you mark the note as done.

<details>
<summary>Separate voice, music and effects tracks</summary>

Give `yapcut.py` a folder instead of a video to listen to each track alone. The folder needs `review/data.json`, plus `review/voice.m4a`, `review/music.m4a` and `review/fx.m4a`, each as long as the video. Notes go to `review/notes.json`.

```json
{
 "video": "my-video.mp4",
 "lines": [{ "start": 0.0, "end": 1.9, "text": "The harbour wakes up slowly." }]
}
```

`video` is relative to the folder, and `lines` is optional. For the waveforms of each track, add `peaks`: an object with `voice`, `music` and `fx`, each a list of volumes from 0 to 1, 100 per second.
</details>

## Which videos work

Whatever your browser can play: MP4 (H.264) and WebM work nearly everywhere. Files over 1 GB open without a waveform.

## Licence

[MIT](LICENSE). Use it, change it, share it.

The logo is powered by [Paper Shaders](https://shaders.paper.design) ([Apache-2.0](logo/LICENSE-paper-shaders.txt)), with letters from the Anton font.
