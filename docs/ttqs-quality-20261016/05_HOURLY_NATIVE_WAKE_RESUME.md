# TTQS ONE｜R12.4-HF1 原生生產補漏與故障恢復（2026-11-30）

PROJECT_ID=TTQS_ONE
DOT_CADENCE=EXISTING_NATIVE_30M_BOUNDED_PRODUCTION_RECOVERY
CODEX_CADENCE=EXISTING_NATIVE_120M_FAILURE_RECOVERY
PURPOSE=WATCHDOG_NOT_THROTTLE
DOT_CONFIGURED=UNKNOWN_UNLESS_NATIVE_READBACK
DOT_NATURAL_TRIGGER=UNKNOWN_UNLESS_NATIVE_EVENT
DOT_OS_EXECUTION=UNKNOWN_UNLESS_LINKED_EXECUTION_EVIDENCE
CODEX_CONFIGURED=UNKNOWN_UNLESS_NATIVE_READBACK
CODEX_NATURAL_TRIGGER=UNKNOWN_UNLESS_NATIVE_EVENT
CODEX_OS_EXECUTION=UNKNOWN_UNLESS_LINKED_EXECUTION_EVIDENCE
WINDOWS_NATIVE_EFFECTIVE=UNKNOWN

本文件記錄既有排程的分工，不是原生排程設定、自然觸發或 OS 執行的證明。GOAL 原生目標已對齊 R12.4-HF1；本檔不修改 GOAL、排程、路由或費用。舊 60m/Hourly、Supervisor 及歷史事故仍在 Git history，不是現役施工節奏。

## 兩條既有原生節奏：權責不同、狀態分開核實

- **Dot 原生 30 分鐘**：僅作有界生產補漏；Dot 是唯一派工與監督者，負責獨立驗收及交付核驗。沒有材料差異或新終態時，只做必要狀態讀回後安靜結束；不重派、不重驗同 SHA／同範圍，也不重複通知。
- **Codex 原生 120 分鐘**：僅作既有 GOAL 的故障恢復；只在原 GOAL 工作階段接續已派且合法 READY，不自行派工、不重派、不另開對話、不修改 GOAL 或任何排程。120 分鐘不是已派工作的施工等待門檻。
- 兩個週期各司其職，不互相觸發或替代，不形成第二控制面。週期文字只描述既有契約，不證明已設定、自然觸發或 OS 執行。

1. 分別從 Dot 與 Codex 各自可用的原生介面讀回兩個既有任務的 task ID、owner/thread/workspace、enabled、週期、last/next run 與實際 prompt；分開記錄 CONFIGURED、NATURAL_TRIGGER、OS_EXECUTION 及其來源時間。未讀回的欄位寫 UNKNOWN。不得新增排程、修改排程或私有 TOML/DB 假稱套用。
2. Codex 只接續 Dot 已派且合法 READY；先核對 owner、work_id、精確來源／候選 SHA、最後活動與未結外部效果。現役 Writer 不重啟或重派；只等 Dot 裁決或沒有已派 READY 時，不自行派新文件、不另開對話，也不自授品質 PASS。
3. Dot 是唯一生產派工、監督及獨立品質裁決者；Codex 負責施工、Word 原生製作、確定性技術驗收與唯一共享整合。W1/W2 僅處理 Dot 已派隔離範圍；PID、serve/GUI、面板或通知本身不算工作完成。
4. 無材料差異時只做必要的原生 OS/Git/hash 唯讀檢查，不喚醒高階模型；原生排程本身可能消耗額度，不能保證零 Token。429、權限或 Word 失敗只隔離精確車道，不繞過配額、不變更模型／費用設定；無實質變化不重派、不重驗、不重複通知，其他已派 READY 照常。
5. 同一 doc/revision、共享 register/CURRENT/GitHub ref 避免雙主；未知外部效果先同來源讀回，不能盲重送。QA 僅綁同一候選 SHA；保留 SAMPLE/REAL 與 Human 費用、Production、身分及正式接受 Gate。0042 維持本案 LOCAL_ONLY，除非 Human 另有明確指令，即使本機 PASS 也不得遠端。0104 R07I 的兩檔 exact 授權與交付已閉合，不重做、不重送，也不延伸至其他檔案；每次公開寫入前，Dot 依既有授權核對 exact-SHA、儲存庫、完整 ref 及逐檔路徑；已授權的範圍不逐件重問。授權不明或有保密限制時不刊登。候選文件的公開整合須通過現行 HF1 防誤傳檢查。
6. Dot 與 Codex 各自分開驗證 CONFIGURED、NATURAL_TRIGGER、OS_EXECUTION；GOAL 已對齊不代表排程已設定、曾自然觸發或 OS 已執行。缺少同一任務 ID／事件／工作輸入輸出鏈的原生證據一律寫 UNKNOWN。另分開記錄 MATERIAL_DELTA 與必要的 GITHUB_RAW_BYTE_READBACK；只回報真實增量、候選 SHA、精確阻擋及下一個已派 READY，不寫重複長篇日誌。
