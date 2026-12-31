# 相對於原專案的修改

基準：[ShiYu0318/mAIjong](https://github.com/ShiYu0318/mAIjong) commit `e8218343cee82d09fbba18513603ebe973c53f42`。修改日期：2026 年 12 月。

- 移除強化學習：環境包裝、特徵編碼、reward、神經網路模型、訓練與評估程式、搜尋式代理、`research/`。
- 移除實驗室頁面與其 API、訓練任務，以及訓練、模擬、發布用的 GitHub workflows。
- 電腦玩家只保留隨機與規則式代理。
- 更換名稱與圖示；套件 `maijong_sdk` 改為 `tw16_sdk`，環境變數前綴 `MAIJONG_` 改為 `TW16_`。
- 移除原專案的截圖與參考圖片，改寫 README。

逐檔差異可用 `git diff e8218343cee82d09fbba18513603ebe973c53f42` 查看。
