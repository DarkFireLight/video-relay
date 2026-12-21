# video-relay

> Orchestrates batches of HLS video downloads and automatically uploads them to a Telegram group.

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](file:///run/media/david/Info%20Variada/Proyectos%20de%20programación/Proyectos%20en%20Python/Anime%20Trailer%20Ubuntu/LICENSE) [![Python](https://img.shields.io/badge/Python-3.8+-green.svg)](https://www.python.org/)

**What problem does it solve?** Heavy HLS downloads plus manual one-by-one uploads to Telegram. `video-relay` automates the entire pipeline: you take a list of videos, download them, and send them to a supergroup (including threads/topics) — tagged, with history, and with no 50 MB cap (it uses your user account via MTProto, not the Bot API).


## Table of contents

- [Demo](#demo)

- [How it works](#how-it-works)

- [Requirements](#requirements)

- [Installation](#installation)

- [Configuration](#configuration)

- [Usage](#usage)

- [Project structure](#project-structure)

- [Logs and outputs](#logs-and-outputs)

- [Contributing](#contributing)

- [License](#license)


## Demo

<img width="480" height="270" alt="salida" src="https://github.com/user-attachments/assets/632d5bf3-a675-44c4-af75-1d7a36ad8df4" />


## How it works

```
┌─────────────┐     ┌───────────────────────┐     ┌──────────────────────┐  
│  lista      │ ──▶ │  HLS downloads (bash) │ ──▶ │  Telegram upload     │  
│  (URLs)     │     │  BashDownloader       │     │  (MTProto / Telethon)│  
└─────────────┘     └───────────────────────┘     └──────────────────────┘  
                                                              │  
                                                              ▼  
                                    tag (\#hash) + file  
                                    + entry in "Registro de uploads.txt"
```

1. You load a **list** of m3u8 videos files to download. Take a look at the file “lista” for a structure reference.

2. The **HLS downloads** are orchestrated (handled by `BashDownloader`).

3. For each file that is ready, a **tag** is generated from the path (e.g. `\#video\_name`) and it is posted to the chat/thread, with the tag landing *before* the file.

4. Every upload is **logged** in a text file next to the script.


## Requirements

- **Python** 3.1x+

- **Telethon** (for the MTProto upload)

- **ffmpeg**

- A Telegram account with API credentials (`API\_ID` / `APP\_HASH`)

- All communication should pass through a proxy server. Take a look to *[proxy server project](https://github.com/DarkFireLight/Proxy-Server.git).

- *The Chat\_Id and the Thread\_id of the super group chat where all videos will be uploaded to. 



## Installation

```
\# 1) Clone the repository  
git clone https://github.com/DarkFireLight/video-relay.git  
cd video-relay  
  
\# 2) Create a virtual environment (recommended)  
python -m venv .venv  
source .venv/bin/activate        \# Windows: .venv\\Scripts\\activate  
  
\# 3) Install dependencies  
pip install telethon  

```


## Configuration

The script reads its configuration from **environment variables** (see `set\_env\_vars`).

| Variable | Type | Description |
| - | - | - |
| `API\_ID` | int | Your Telegram API ID (from [https://my.telegram.org](https://my.telegram.org/)) |
| `APP\_HASH` | str | Your Telegram API hash (from [https://my.telegram.org](https://my.telegram.org/)) |
| `PHONE\_NUMBER` | int | Your phone number in international format, no `+` or spaces (e.g. `506...`) |
| `CHAT\_ID` | int | ID of the destination group/supergroup |
| `THREAD\_ID` | int | ID of the thread/topic to post to (or `General`) |


### Getting your Telegram credentials

1. Go to [https://my.telegram.org](https://my.telegram.org/) and sign in.

2. Open **API development tools**.

3. Create an app and copy your `api\_id` and `api\_hash` into `set\_env\_vars`.


## Usage

Step one: activate the virtual environment.

```bash
source bin/activate
```
Step two: run the batch file with the list as a parameter.

```bash
source python `BashDownloader\_V2.6.0.1 lista`
```

Behavior:

- `BashDownloader\_V2.6.0.1 starts downloading and merging all HLS segments into individual videos.`

- `Then if the video file has a higher bitrate, the script transforms it to a h264 video codec using the bitrate especified into the text file (for this example, it is called lista). If not, the video track is copied to the outcoming transformed file, and the audio track re-coded and amplified three times.`

- `After generating the transformed video file, it deletes the previous one.`

- `The last process happens in four different threads running in paralell for the whole list of videos taking four videos by turn.`

- `After processing the whole list of m3u8 files, the BashDownloader\_V2.6.0.1 script runs another loop to start uploading the files to the Telegram super group for storage.`

- First it sends the **tag** (a `\#...` string generated from the path) as a text message.

- Then it uploads the **file** within that same thread message.

- It logs the tag in `Registro de uploads.txt`, next to the script.

- If the path contains a `Latino` segment, it appends `Audio Latino` to the tag.

> \[!WARNING\] **First run:** Telegram will ask for the SMS code (and your 2FA password, if you have one). Afterwards the session is saved in `telegram\_session` and subsequent runs go straight through.


## Project structure

| File | Description |
| - | - |
| `Anime trailer.py` | Telegram upload script (MTProto/Telethon). |
| `BashDownloader\_V2.6.0.1` | *Main Bash script that orchestrates all video relay phases. Check on Usage section to know how to run it.* |
| `LoggerMod.py` | Logging module used by the scripts. |
| `set\_env\_vars` | Template of example environment variables. |
| `lista` | *Text file containing groups of three lines per video with no blank lines. The first one is the absolute path for the m3u8 file of the HLS stream. The second one is an integer that denotes the bitrate of the outcoming video file. The third one is the absolute path for the final video without mp4 extension. The script makes it for you.* |
| `LICENSE` | GPL-3.0 license. |



## Logs and outputs

- **`Registro de uploads.txt`** — a file next to the script that every upload appends to (path + tag used). Useful as a history/audit of what has been sent.

- **`telegram\_session`** — the MTProto session created on the first run. **Do not commit it to the repo** (it contains your authenticated state). Add it to `.gitignore`.


## Contributing

1. Fork the repo.

2. Create a new branch for your change: `git checkout -b my-change`

3. Run the tests / verify the flow.

4. Commit with a clear message: `git commit -m "describe the change"`

5. `git push origin my-change` and open a **pull request**.

**Bug reports:** use [Issues](https://github.com/DarkFireLight/video-relay/issues).


## License

Distributed under the **GPL-3.0** license. See [LICENSE](file:///run/media/david/Info%20Variada/Proyectos%20de%20programación/Proyectos%20en%20Python/Anime%20Trailer%20Ubuntu/LICENSE).


## Author

**David Padilla** — Costa Rica 🇨🇷

> **Email: Jesusdavid.lk@gmail.com**

