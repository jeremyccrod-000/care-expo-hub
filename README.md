# 銀髮與智慧醫療展會資訊站 (CareExpo Hub)

線上展示網址：https://jeremyccrod-000.github.io/care-expo-hub/

## 作業功能對應
- **國內外展覽資訊**：收錄台灣（國內）與國際（國外）展會，提供展期、地點、主辦單位、官網連結與一鍵加入 Google 行事曆。
- **主題分類與多維度篩選**：完整涵蓋 **輔具、長照、遠距醫療、智慧醫療** 四大領域，支援關鍵字搜尋、國內外切換、主題下拉／標籤篩選，以及展會清單／月曆雙模式檢視。
- **全自動更新（免手動維護）**：透過 GitHub Actions（`.github/workflows/update-expos.yml`）每日定時執行 Python 同步腳本（`scripts/sync_expos.py`），自動從雲端資料源（Google Sheets CSV）抓取最新展期、去除重複項目、自動刪除已結束之過期展覽，並寫回 `data.json` 觸發 GitHub Pages 重新部署。
- **銀髮友善設計**：提供 A / A+ / A++ 三段字體大小即時切換與瀏覽器記憶功能。
