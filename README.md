# TW16 麻將（taiwan-mahjong-env）

台灣十六張麻將的遊戲環境與網頁介面：純 Python 規則引擎、FastAPI 後端、Next.js 前端。

> **出處**：本專案衍生自 [ShiYu0318/mAIjong](https://github.com/ShiYu0318/mAIjong)，原作者為 ShiYu Huang（黃士育）與 mAIjong contributors，基於 commit `e8218343cee82d09fbba18513603ebe973c53f42`。
> 本版本移除了強化學習相關架構並更換名稱與圖示。這不是原專案的官方版本，問題請回報至本 repo。修改內容見 [MODIFICATIONS.md](MODIFICATIONS.md)。

## 內容

| 目錄 | 職責 |
| --- | --- |
| `engine/` | 零執行期依賴的台灣十六張規則、向聽、台數與牌局狀態 |
| `ai/` | 規則式電腦玩家、出牌提示、教學分析與批次模擬（不含機器學習） |
| `backend/` | FastAPI、WebSocket 房間、資料庫、錄影與競技場 |
| `frontend/` | Next.js、React、PixiJS 牌桌介面 |
| `sdk/` | 自訂代理程式介面與提交工具 |

電腦玩家 Lv1 為隨機出牌，Lv2–5 是不同強度的規則式代理。

## 快速開始

需要 Python 3.12+（建議用 [uv](https://docs.astral.sh/uv/)）、Node.js 20+ 與 pnpm。

```bash
uv sync --extra backend
(cd frontend && pnpm install)
./scripts/dev.sh
```

開啟 <http://localhost:3000>。API 文件在 <http://localhost:8000/docs>。環境變數見 [`.env.example`](.env.example)。

在終端機試玩規則引擎：

```bash
uv run python -m engine.cli play --seed 1
```

## 接入自己的代理程式

```python
from tw16_sdk import Action, BaseAgent, Observation

class MyAgent(BaseAgent):
    def decide(self, obs: Observation, legal_actions: list[Action]) -> Action:
        return legal_actions[0]
```

```bash
uv run python -m tw16_sdk.evaluate --agent my_agent.py:MyAgent --opponent greedy --games 200
```

上面的 `my_agent.py` 是你自己建立的檔案。想直接試跑，可以用內建範例：

```bash
uv run python -m tw16_sdk.evaluate --agent sdk/examples/greedy_agent.py:MyGreedyAgent --opponent greedy --games 200
```

範例在 `sdk/examples/`。引擎以 `apply_action(state, player, action)` 回傳新狀態，固定種子加動作序列即可重播牌局。

## 測試

```bash
uv run pytest
uv run ruff check .
uv run mypy
(cd frontend && pnpm lint && pnpm typecheck && pnpm e2e)
```

第一次跑 `pnpm e2e` 前，要先下載 Playwright 用的瀏覽器：

```bash
(cd frontend && pnpm exec playwright install chromium)
```

Linux 若缺少系統函式庫，改用 `pnpm exec playwright install --with-deps chromium`（需要 sudo）。

`pnpm e2e` 預設使用 port 8010（API）與 3110（網頁）。若已被占用，可以改用其他 port：

```bash
(cd frontend && E2E_API_PORT=8017 E2E_WEB_PORT=3117 pnpm e2e)
```

## 授權

平台程式碼採 [Apache-2.0](LICENSE)，`sdk/` 採 [MIT](sdk/LICENSE)。原作者版權聲明與第三方授權見 [NOTICE](NOTICE)。
