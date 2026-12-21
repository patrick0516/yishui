# 聲音素材來源與授權

試玩版的所有聲音（`music/`、`ambience/`、`sfx/`）都是 `tools/audio/synth_audio.py` 用程式合成的：撥弦用 Karplus–Strong，鼓、海浪、風、蟲鳴用濾過的雜訊，笛子用正弦波加氣聲。沒有取用任何外部錄音或取樣。本專案把這些檔案以 **CC0 1.0**（公眾領域）釋出。

重新產生：`python3 tools/audio/synth_audio.py assets/audio`（需要 numpy、ffmpeg；同一個種子每次結果一樣）。

| 檔案 | 用在哪 | 怎麼做的 |
| --- | --- | --- |
| music/title.ogg | 標題畫面、序章的夢 | D 宮五聲音階撥弦分解和弦，加笛子旋律 |
| music/village_day.ogg | 白沙澳清晨、白天 | 撥弦旋律（D 宮）加低音 |
| music/village_dusk.ogg | 白沙澳黃昏 | 撥弦旋律（B 羽調），比較稀疏 |
| music/dawn_tension.ogg | 第二天清晨燭司查人 | 低持續音、零星的低音撥弦和悶鼓 |
| music/night_raid.ogg | 戰鬥一：海寇夜襲 | 低鼓、反拍木魚聲、低音弦反覆音型 |
| music/battle.ogg | 戰鬥二：燭司 | 較快的鼓、低音弦和撥弦高音旋律 |
| ambience/harbor_day.ogg | 白沙澳白天、黃昏 | 海浪（濾過的雜訊，一波波起伏）加遠處海鷗 |
| ambience/harbor_night.ogg | 夜裡 | 較輕的海浪、夜風、蟲鳴 |
| ambience/indoor.ogg | 屋內 | 低的屋內底噪、隔著牆的浪聲 |
| sfx/*.ogg | 介面、打字、揮刀、命中、暴擊、格擋、閃開、倒地、金創藥、竹哨、附身、開門 | 程式合成 |

## 換成外部素材時

只能用 **CC0** 授權的檔案（例如 Kenney 的音效包、OpenGameArt 上授權欄寫 CC0 的）。每換一個檔案，在這張表加一列：檔案、來源網址、作者、授權，並把 `data/audio/audio.json` 指到新檔案。風格以古風或至少不違和為準，有現代感的寧可不放。
