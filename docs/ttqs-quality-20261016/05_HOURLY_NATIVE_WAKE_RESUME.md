# TTQS ONE｜既有執行入口的補漏與故障恢復

每次啟動或恢復 Session，先 fresh-read GitHub main/README.md 的最新 Human Mission 與本施工分支 AGENTS.md，記錄實際 HEAD、檔案 SHA 和讀取時間；本機 README 副本若落後，以最新遠端 Mission 為準。再依該 Mission 恢復工作。舊 Session 提示、Prompt、checkpoint、Q60 文字及歷史政策只作追溯證據，不得因恢復而重新成為施工命令，也不得復活已取消的席次、批准或等待限制。舊 R12.4-HF1 的 30m／120m 固定描述及「只能等待 Dot 已派 READY」已不作現役施工限制。[歷史原文](https://github.com/PT-Original-Point/ttqs-one/blob/a3df7b09a3666f1dc02bd2e91a298ca3bcaac9ee/docs/ttqs-quality-20261016/05_HOURLY_NATIVE_WAKE_RESUME.md) 僅供追溯。

- 所有已授權且實際可用的引擎持續施工、審查、返工、補位；沒有待審件就直接施工。有現役會話時不等待排程，也不把回報設為停工點。不需要為換 Session 重複請准。
- 既有 Q60 或其他實際保留的原生恢復機制只作故障補漏；本檔不設定、不新增、不變更任何排程。實際 task ID、owner、週期、自然觸發與程序狀態，以原生讀回為準；缺證據填 UNKNOWN。
- 恢復時核對真正活躍的 owner、候選及未結外部效果，避免重複施工或盲目重送。舊 checkpoint 不得復活已完成、失效或被新 Mission 取代的工單。
- 429、平台權限、費用或單件缺陷只隔離受影響入口／工單。有人值守不須先證明無人值守。遵守真實供應者限制、私人 ACL、獨立審查、共享寫入排他、0042 LOCAL_ONLY 及 04 的公開發布要求。
- 只報實際開工、產出、品質及自主續派，不把排程通知、PID、GOAL ACTIVE 或空的健康檢查冒充文件產能。
