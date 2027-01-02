# Orca PM Kit

[English](README.md) | 繁體中文

對 [Orca](https://github.com/stablyai/orca) bot 說一句話，它就會把自己設定成專案 PM：把 PM 角色合併進自己的 `SOUL.md`，並安裝這個角色需要的 skill。

兩頁圖解說明，繁體中文，可切換英文：

1. [認識 Orca](https://minkuanishere.github.io/orca-pm-kit/skills/orca-pm-setup/assets/pages/orca-intro.html)：你、PM bot 和 worker 怎麼合作，附一個真實案例
2. [用法與 Prompt](https://minkuanishere.github.io/orca-pm-kit/skills/orca-pm-setup/assets/pages/orca-usage.html)：角色、流程、設定方式，以及可以直接複製的 prompt 全文

它們也會隨 skill 一起安裝。問 bot「這套怎麼用？」，它會給你本機檔案的位置。

背景說明：我的[使用筆記](docs/field-note.zh-TW.md)，談為什麼一個專案用一個 PM、代價是什麼，以及我用 Orca 做的專案。[示範影片](https://youtu.be/VuwCp-BazBs)。

## 誰做什麼

| 誰 | 負責 | 不做 |
|---|---|---|
| **你**（Product Owner） | 提需求，核准計畫、merge 和 release | 管理 agent session |
| **孵化 PM**（所有點子共用一位） | 把點子變成 `HANDOFF.md`，由你核准 | 寫程式碼、啟動 worker |
| **專案 PM**（每個 repository 一位） | 訂驗證標準、規劃、派工、檢查證據 | 預設不寫產品程式碼，不會自行 merge |
| **Worker**（由 Orca 啟動） | 寫程式碼，附上測試輸出回報 | 啟動其他 worker |

## 安裝

需要 Python 3.9 以上。只要安裝 `orca-pm-setup`，另外三個 skill 已經包在裡面，它會裝到正確的 bot。

使用 `npx`（bot 使用 Codex 時，加上 `-a codex`）：

```sh
npx skills add MinKuanIsHere/orca-pm-kit --skill orca-pm-setup -g -a claude-code -y
```

或直接複製資料夾：

```sh
git clone https://github.com/MinKuanIsHere/orca-pm-kit.git
mkdir -p ~/.claude/skills
cp -r orca-pm-kit/skills/orca-pm-setup ~/.claude/skills/
```

兩種方式都會讓你所有的 Claude Code session 能使用這個設定 skill，新建立的 bot 也能用。只想給一個 bot 用時，改為複製到 `~/.orca/bots/<bot>/skills/`。

## 說一句話

開啟與 bot 的新對話，說：

> 設定成專案 PM

或「設定成孵化 PM」。還沒有 bot？請現有的 bot「幫我建立一個 PM bot」。Orca 會顯示卡片，你按下 **Create bot** 後，再對新 bot 說這句話。

**它會問你**：專案名稱和 repository 路徑（專案 PM），或點子資料夾（孵化 PM）；你原有的規則和角色互相矛盾時，也會問你以哪個為準。

**它會修改**下列檔案，只限這個 bot 的資料夾，而且你看過 diff 並同意後才寫入：

- `SOUL.md`：加入角色。標題、用途、「How I work」和 `## Never` 都會保留，其中 `## Never` 絕不修改。先前手動貼上的角色，即使 Markdown 已經壞掉，也會在原處修復。
- `skills/`：兩種角色都有 `handoff-brief`；專案 PM 另外有 `research-experiment` 和 `legacy-audit`。已有不同版本時，不會沒問就覆蓋。
- `backups/orca-pm-setup/<日期>/`：每個被修改檔案的備份。

預設使用繁體中文。用英文對話或要求英文時，會改用英文版。

## 檢查、更新、移除

- **檢查**：說「檢查設定」。它會回報缺少的 skill、沒填的佔位文字和被跳脫的 Markdown，不做任何修改。
- **更新**：重新執行安裝指令（或重新 pull 並複製），再對每個 bot 說「更新 PM 設定」。一樣會先給你看 diff。
- **從 bot 移除**：刪除 `SOUL.md` 中兩個 `orca-pm-kit` 註解之間的內容，或把備份複製回來，再刪除 skill 資料夾。
- **移除設定 skill**：執行 `npx skills remove orca-pm-setup -g`，或刪除 `~/.claude/skills/orca-pm-setup`。

## 三個工作 skill

不使用 Orca 也能用：

| Skill | 用途 |
|---|---|
| [`handoff-brief`](skills/handoff-brief) | 工作換人接手時，產生或檢查 `HANDOFF.md` |
| [`research-experiment`](skills/research-experiment) | 執行有門檻和停損點的實驗 |
| [`legacy-audit`](skills/legacy-audit) | 先健檢、建立 baseline，再小步優化 |

`SKILL.md` 是繁體中文版，旁邊的 `SKILL.en.md` 是英文版。手動複製又想用英文時，用 `SKILL.en.md` 取代 `SKILL.md`。在 Orca 以外，`orca-pm-setup` 會依你使用的語言提供這三個 skill。

電腦上有 PM bot 時，不要把這三個 skill 裝到全域：Claude Code 會優先使用 `~/.claude/skills`，而不是 bot 自己的版本。

## 測試範圍

0.1 版，在 Linux（WSL2）、Python 3.14 和 Claude Code 2.1.358 上測試過：

- 合併、檢查、備份和拒絕規則的自動化測試：`python3 -m unittest discover tests`
- 用 headless Claude Code 在臨時資料夾中進行的八段對話，多數資料夾模仿 Orca bot 的結構
- 在三個真正的 Orca bot 上執行唯讀檢查
- 2026-12-27 在一個真正的 Orca bot 上完成整套設定：修復先前手動貼上的專案 PM 角色，並加入三個工作 skill
- 兩頁圖解說明的中英文版在手機、平板和桌面寬度下的顯示，以及列印成 PDF，只用 Chromium 測過
- 2026-12-27 從 GitHub 安裝，使用 `npx` 和複製資料夾兩種方式：裝好的檔案和這個 repository 完全相同

沒有測試：在真正的 Orca bot 上從零開始設定，以及設定孵化 PM；用 Codex 或其他 agent 進行設定對話、macOS、Windows、3.14 以外的 Python 版本。也沒有量測這套設定是否讓成果變好。

## 限制

- 角色只是指示，不是鎖。重要的限制仍要靠權限和 branch protection。
- 使用 PM bot 會比單一 session 用掉更多 token。
- 腳本只比對文字。語意上的矛盾由 bot 判斷，可能會漏掉，請自己看過 diff。

## 授權

[MIT](LICENSE)

作者：[陳旻寬 Min-Kuan Chen](https://minkuanishere.github.io/min-kuan-cv/)
