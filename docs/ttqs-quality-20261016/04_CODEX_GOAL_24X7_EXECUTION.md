# 2026-11-29 Human R12.4 生產增量覆寫（承接 R12.3）

COMMAND=TTQS_ONE_R12_4_PRODUCTION_INCREMENT_20261129

- Dot 維持唯一派工、監督與獨立品質裁決者；Codex 維持唯一共享寫入與整合者，只能整合 Dot 對同一 exact SHA 明確裁決通過的候選。W1/W2 僅在 Dot 指派的隔離範圍工作，避免交叉 Writer。
- Word 前先完成該文件的內容、來源、數學、正反例與替換清冊；同根因缺陷集中一次修補。靜態或獨立語意仍未收束時不渲染。候選固定 exact SHA 後，才依既有原生 Word 流程驗證。
- QA 證據按 exact SHA 繼承；跨版只可對照有效基線逐頁比對，未變頁須頁面影像位元組相同，所有變動頁直接檢視。相同 SHA／相同範圍不重跑 Word 或已通過驗收。
- 現役合法工作不等 120 分鐘排程；排程仍只作故障補漏。保留 R12.3 的完整品質、安全、SAMPLE/REAL 與 Human Gate。
- 共享只限 Dot 已核准的精確 SHA 與有界路徑；寫入前 fresh-read HEAD 並排除競爭寫入，寫入後從同一 ref 原始讀回並核對 SHA-256及既有索引。不得擴大路徑、狀態或外部效果。
- **整合前置順序：Human 特定限制 → exact-SHA 品質裁決 → 遠端範圍授權。** 若 Human 對候選標為 `LOCAL_ONLY`，立即拒絕該候選的遠端 staging、blob/tree/commit/ref 寫入及品質索引變更，即使本機品質 PASS；本機 PASS 保留為本機事實，`formal_acceptance` 原值照留，兩者不互相改寫。只有獨立明示且完整吻合的授權才可進遠端前置：`candidate_sha256`、repository、完整 ref，以及逐一列明的允許檔案路徑；以任何泛稱/資料夾範圍代替逐檔清單、缺值、歧義或不吻合，一律在任何候選 staging 前 fail closed。品質 PASS、Dot 的品質裁決、標題/檔名及一般加速指示都不是遠端授權。遠端前置只封鎖受限候選，其餘獨立本機 READY 照常施工。
- **既有整合前置的確定性負向案例：** 0042 R06C-R01，候選 SHA-256 `3b37f2df2dc0f9d93a49227ac42281cf4e8a03340fa82573af631895c20c6b0e`，具有本機候選品質 PASS，但 Human 限定 `LOCAL_ONLY`。預期結果必須是 `DENY_LOCAL_ONLY`，發生於候選 staging 之前；不呼叫任何 staging/遠端寫入、不改既有品質索引或歷史，也不改正式接受狀態。此例只驗證該候選的遠端限制，不作整體撤回或不可逆清理授權。
- 2026-11-29 現役範圍：Dot 正以 OpenCode 隔離處理 0089 內容包，不得交叉派工；0085 保留給獨立 W2，僅在路由與配額合規已驗證時使用。優先接續既派 0104 R07H 兩處結構分頁退件及 0103 局部流程，不重製全文、不在內容／來源／數學／清冊及靜態／語意收束前重渲。0042 僅本機候選、不得整合；0110 不重驗。此現役排序取代 R12.3 舊目標清單，已完成項不重派。
- 本覆寫不改排程、模型路由、費用或速度設定，不新增控制文件、Supervisor、資料庫或審查 Gate。

# TTQS ONE｜R12.3 現役交接覆寫（2026-11-27）

COMMAND=TTQS_ONE_R12_3_INTEGRATOR_HANDOFF_DOT_R123_20261127
PROJECT_ID=TTQS_ONE
REPO=PT-Original-Point/ttqs-one
PR=92

依 R12.3 交接立即收束既有候選：0031 `fff554e6b1424f4485b99956dcaf5183a76f2864ede454386d9315cd55d8d78e`、0055 `85c329617ef7146ad1569fc3ebd841ab7ce5a0c5e183cbabc7ac6474109ded94`、0134 `f09248f678ba6cc13e426440a3a0be0d04652d4e0203be8a54fd917a37c814f5`。SHA 是待核候選識別，不代表通過；0134 為 R02 內容、R03 版面嘗試。0091 R11 維持隔離，不得上傳或放行。

Dot 唯一負責派工、監督、獨立稽核、候選品質裁決、拒收／返工、成果回收與交付驗證；Codex 負責施工、Word 製作、確定性技術檢查，並是唯一共享狀態／PR #92 寫入與整合者，不取得競爭派工或品質裁決權。Codex 只可整合 Dot 已按 exact SHA 明確核准的候選。W1/W2 只在 Dot 派發的隔離範圍工作。核驗同一候選 SHA 的必要技術／計算、Word 原生全頁視覺及獨立語意範圍；只對同 SHA 且有效的證據沿用。跨版視覺繼承須逐頁比對頁面影像位元組，直接檢視所有變動頁。完成後由 PR 同 ref 讀回原始位元組、核對檔案 SHA-256，再更新既有品質索引。沒有讀回前不得標交付或品質合格。

此覆寫只改交接角色與候選收束方式；不改模型、速度、排程、費用、正式接受或 SAMPLE/REAL Gate，不新增並存規格或控制機制。以下 R12.2 內容繼續適用於未被本覆寫明確取代的項目。

# TTQS ONE｜R12.2 GOAL 輕量銜接（2026-11-18）

PROJECT_ID=TTQS_ONE
REPO=PT-Original-Point/ttqs-one
PR=92
BRANCH=work/ttqs-one-document-quality-contract-20261016
STATUS=GITHUB_CANDIDATE; WINDOWS_GOAL_READBACK=UNKNOWN

Human 已表示在 Codex App 修改原生 GOAL 至 R12.2；本檔只是 GitHub 候選施工規則，不修改或證明原生 GOAL 已保存。

目標：依官方 129 個具名方框、正式 crosswalk/142 歷史序號及必要複合拆件，為屏東縣原始點關懷協會交付完整高品質、可編輯的 SAMPLE/SYNTHETIC DOCX；28 個「其他」未命名不得湊數，不偽造 REAL、外部證明、簽章或核准。

執行：
1. 新 session、故障、未知效果或材料差異才做有界 OS/GitHub/候選 SHA readback；不每次全文讀 10/26 R12、06 舊事故或全部歷史。
2. 選最短合法交付路徑；既有同 SHA、同範圍已通過的 QA/正文不得重做。非阻斷 LOW 意見不開新一輪全文修版。
3. 可授權且實際可用的 W1 OpenCode v2/W2 Antigravity CLI 優先承擔獨立文稿、來源分析、局部修補與獨立語意；不同 doc_id 可按資源並行。Codex 聚焦唯一派工/整合、確定性數學/來源 QA、Word 原生全頁檢查、GitHub raw-byte readback。
4. 派工成功要有實際 OS work_id/PID/session、原始輸出與可採用正文/審查，絕不以 serve PID、requested model、exit0 或 Worker 自稱 PASS 判定。受限配額/安全規則只封精確 lane，不轉未授權付費、不繞過平台；沒材料差異不叫模型。
5. 活躍合法工作階段每段終態即接下一 READY，120 分鐘唯一原生排程只是故障補漏，非時間配額。缺原生 Windows 存活/自然觸發證據標 UNKNOWN。
6. 品質與安全完整繼承 Human 最新 Mission、AGENTS.md、必要 01～03 文類及驗收：完整可重算 SAMPLE、正確文類、同候選 SHA 技術/Word 全頁/真正獨立語意、SAMPLE/REAL、GitHub bytes、Human 正式 Gate。
7. 實際產能只計不同 doc_id 完整合格可取回 DOCX 與具名需求淨覆蓋；不按提交、版本、Worker 數、Token、報告長度計功。僅 material delta 才短回報。

舊 R11/R12 特定文件待辦、60m、歷史 pause/429 與長篇指揮，由 Git history 和 R12 原件保存；只有同類事故重現時按需讀，不是現役復工 Gate。
