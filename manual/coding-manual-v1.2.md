# VAR Coding Manual v1.2 — bộ lọc bất biến theo agent (agent-invariant instrument)

Ngày 2026-09-15, cập nhật 2026-09-16. Trạng thái: bản dùng cho bài nộp. File này là bản v1.2 đang hiệu lực; các thay đổi từ v1 đến v1.2 ghi ở mục 7. Bản dịch tiếng Anh của mục 0 đến 4: `coding-manual-v1.2-en.md` (bản tiếng Việt là bản gốc).
Phạm vi: kỳ thi học thuật K-12 (toán, khoa học, tin, AI, ngoại ngữ, đa môn học thuật). Loại: science fair, robotics, essay/debate, business/arts.

## 0. Mục tiêu và nguyên tắc bất biến

Mục tiêu: bất kỳ agent nào (Claude/GPT/Gemini/local) hay người, đọc cùng bộ URL, cho cùng record → **cùng tier ±1 bậc, cùng giá trị từng field ≥ 90 %**.

Nguyên tắc (chưng cất từ `evaluator-calibration` + `evaluation-rubrics`, đã kiểm chứng trên 194 record):

| # | Nguyên tắc | Vì sao |
|---|---|---|
| I1 | **Field = checklist nhị phân / enum ≤ 4 mức, không thang 1–10** | Thang rộng → agent tụ ở giữa, drift lenient |
| I2 | **Mỗi field có ≥ 1 ví dụ PASS + 1 ví dụ FAIL lấy từ record thật** (mục 2) | Lời "hãy khắt khe" không calibrate; ví dụ mới calibrate |
| I3 | **Không đọc phần "about us / giới thiệu / testimonial" trước khi chấm**; chỉ đọc rules, fee, award, results, committee page | Văn tự-PR của nhà tổ chức prime agent về phía lenient |
| I4 | **Mọi giá trị non-null phải kèm URL + trích dẫn ≤ 25 từ** (`quote`) | Ép grounding, cho phép audit; agent không quote được → null |
| I5 | **Unknown = null, không đoán.** Null bị phạt cố định, minh bạch (S-null: award +6, jury +4, archive +4, entry +5, fee +5) | Sai tệ hơn thiếu; phạt null là động cơ cho nhà tổ chức công khai |
| I6 | **Context mới cho mỗi record** (1 record = 1 lượt gọi, không batch trong 1 context) | Batch → leniency tích luỹ |
| I7 | **Score chỉ từ SIGNAL; ANCHOR (A1–A4) giữ ngoài score** để validate | Tránh vòng lặp nhãn (bài học v0: AUC 1.0 giả) |
| I8 | **Weights đóng băng trong `src/var_rating/score.py`; thay weight = version mới** | Pre-registration |
| I9 | **Probe held-out**: mỗi 50 record, chấm lại 5 record FAIL đã biết; nếu agent cho pass → tái calibrate | Phát hiện decay |

## 1. Quy trình chấm 1 record (agent hoặc người)

```
Input : {id, name, website, aliases}            ← KHÔNG kèm mô tả, KHÔNG kèm điểm cũ
Step 1: mở ≤ 6 trang theo thứ tự: rules/regulations → fees/registration → awards/medal criteria
        → results/archive → committee/jury → contact/legal entity. Ghi URL từng trang.
Step 2: điền SIGNAL S1–S7 theo mục 2, mỗi field: value + url + quote.
Step 3: điền POPULARITY P1–P5.
Step 4: điền ANCHOR A1–A4 (nguồn NGOÀI nhà tổ chức).
Step 5: flags F1–F6 (mục 3), mỗi flag = 1 sự kiện quan sát được + URL.
Step 6: confidence H/M/L; notes ≤ 300 ký tự, chỉ sự kiện.
Output: JSON theo data/schema-v1.json + trường quote_{field}.
Cấm  : từ "predatory", "scam", "uy tín" trong output. Không xếp tier — script xếp.
```

## 2. Bảng field: định nghĩa · nguồn · quy tắc quyết định · ví dụ thật

Ví dụ lấy từ `output/var-scored.json` (id). "PASS" = giá trị an toàn hơn; "FAIL" = giá trị rủi ro hơn — không phải đúng/sai.

### Signals (vào score)

| Field | Định nghĩa quyết định | Nguồn ưu tiên | PASS (id) | FAIL (id) | Null khi |
|---|---|---|---|---|---|
| S1 `organiser_type` | Pháp nhân đứng tên trên rules/receipt. `federation` = hội chuyên môn quốc gia/quốc tế hoặc liên minh olympiad (IMO, IPhO, WRO, VMS); `government` = bộ/sở/trường công; `nonprofit` = có đăng ký phi lợi nhuận tra được; `university`; `private` = công ty; `opaque` = không tìm được pháp nhân / chỉ có tên thương hiệu | footer, terms, đăng ký doanh nghiệp (ACRA, Companies House, dangkykinhdoanh.gov.vn) | `imo` federation; `hsg-quoc-gia` government | `hkimo` private (Olympiad Champion Education Centre Ltd); `wmtc` opaque (không pháp nhân) | Không bao giờ null — dùng `opaque` |
| S2 `entry_mode` | `selective` = phải qua vòng tuyển quốc gia/trường do bên thứ ba; `open-free` = ai cũng đăng ký, không phí; `open-fee` = ai cũng đăng ký, có phí | registration page | `ipho` selective; `bebras-international` open-free | `sasmo` open-fee | Không tìm được registration page |
| S3 `fee_model` | `free`; `entry` = phí thi vòng 1; `travel` = vòng chung kết bắt buộc mua gói đi lại/khách sạn của BTC; `medal` = huy chương/giấy chứng nhận **mua được** hoặc phí "nhận giải" | fees page, gói tour, đơn nhận giải | `imo` free; `ikmc` entry | `simoc` travel; ví dụ `medal` chưa có trong data — nếu gặp, quote nguyên câu bán huy chương | Không có fees page |
| S4 `award_rate_pct` | Tổng % thí sinh vòng 1 nhận **bất kỳ** giải (vàng+bạc+đồng+khuyến khích/merit) theo rules công bố. Chỉ tính quota %; không suy từ số huy chương/số thí sinh nếu rules không ghi | awards/medal criteria page | `imo` ≈ 50 (½ nhận huy chương, quy chế IMO) — lưu ý PASS ở đây vì sau vòng selective | `hkimo` 60+ (G/S/B/M mỗi ~15–20 %) | Không công bố quota |
| S5 `jury_published` | Y = tên người thật + đơn vị trong ban đề/giám khảo, ≥ 3 người, có trang riêng | committee/jury page | `ioi` Y (ISC list) | `timo` N | — (N nếu không tìm thấy sau 2 trang) |
| S6 `results_archive` | Y = kết quả ≥ 2 năm trước tải được công khai (danh sách giải/điểm) | results page | `imo` Y (imo-official) | `fmo` N | — (N nếu không thấy) |
| S7 `flags[]` | Xem mục 3 | — | — | — | `[]` |

Tiêu chí phụ v1.3 (đề xuất 16/9, **chưa vào score** — thu cho probe set + 54 VN trước, đo AUC tăng thêm rồi mới gán weight; I8):

| Field | Định nghĩa quyết định | Nguồn | Null khi |
|---|---|---|---|
| S8 `own_website` | Y = domain riêng của kỳ thi/BTC (không phải subpage của đại lý, Facebook, Google Form) | website | Không bao giờ null (N) |
| S9 `contact_full` | Đếm 0–3: địa chỉ trụ sở cụ thể (số nhà/đường), số điện thoại, email domain riêng (không gmail). Mỗi mục có quote | footer, contact, terms | Không bao giờ null (0) |
| S10 `score_reported` | Y = thí sinh nhận **điểm số** (không chỉ giải/percentile) — rules/FAQ nói rõ | rules, FAQ, results page | N nếu không thấy |
| S11 `appeal_allowed` | Y = có quy trình phúc tra/khiếu nại điểm (thời hạn, phí, cách nộp) | rules, FAQ | N nếu không thấy |
| S12 `script_review` | Y = thí sinh được xem lại bài làm/đáp án chấm của mình (không chỉ đáp án chung) | rules, FAQ | N nếu không thấy |
| S13 `contact_shared` | Đối chiếu S9 **giữa các record**: cùng địa chỉ / số điện thoại / email domain với ≥ 1 kỳ thi khác có `organiser` khai khác tên → ghi danh sách id trùng. Trùng → tự động sinh flag `shared-contact-network` (+4, trong trần 12) **và** đưa record vào hàng đợi "kiểm tra sâu" (mục 3, bước 2): đăng ký doanh nghiệp, người đại diện, lịch sử tên miền, có cùng tài khoản nhận tiền không. Không ghi kết luận "lừa đảo"; ghi hành vi + URL (I-nguyên tắc từ vựng) | script đối chiếu sau khi thu S9 (`data/contact-dedup.json`) | `[]` |

Lý do: S8–S9 = khả năng truy trách nhiệm (Luật QC 2025: quảng cáo dịch vụ giáo dục phải nêu tên, địa chỉ tổ chức); S10–S12 = công bằng thủ tục (hr-ai R3: quyết định phải giải thích được, có kênh khiếu nại). Kỳ vọng: federation olympiad có S10–S12 gần như mặc định (IMO công bố điểm từng bài, coordination), kỳ thi thương mại thường chỉ báo giải.

### Popularity (vào popularity index, không vào risk)

| Field | Quy tắc | Ghi chú |
|---|---|---|
| P1 `countries_participating` | Số quốc gia **kỳ gần nhất** theo trang kết quả/hình chụp lễ; nếu chỉ có "claimed" của BTC → ghi + `claimed:true` | Kỳ thi quốc nội = 1 |
| P2 `entrants_annual` | Số thí sinh kỳ gần nhất, **không lấy số luỹ kế "since 2010"** | Kỳ có nhiều vòng: lấy vòng 1 |
| P3 `A4_years_verified` | Số năm có kết quả lưu trữ đếm được; 0 = chưa đếm (script fallback = 2026 − founded_year) | |
| P4 `wiki_article` | Y nếu có bài Wikipedia bất kỳ ngôn ngữ **không do BTC tạo** (check lịch sử sửa) | |
| P5 `vn_participation` | Y = có đại lý/vòng thi tại VN kỳ gần nhất; P = lẻ tẻ; N; U | |

### Anchors (held-out — chỉ dùng validate; script chỉ dùng A1 làm floor/cap)

| Field | Quy tắc | Nguồn phải NGOÀI site BTC |
|---|---|---|
| A1 `A1_federation` | Y nếu (a) là kỳ thi của liên minh olympiad quốc tế/khu vực, hoặc (b) được hội chuyên môn quốc gia dùng làm vòng tuyển đội tuyển. **Công ty tư nhân không bao giờ Y** (bug đã sửa: dr-ct, bebras) | Site liên minh, site hội chuyên môn, quyết định thành lập đội tuyển |
| A2 `A2_ministry_whitelist` | Mã jurisdiction có **công văn/quyết định/trang chính thức của Bộ hoặc Sở nêu tên kỳ thi**: `VN-MOET`, `VN-SoGD-<tỉnh>`, `CN-MOE-2025`, `HK-EDB`, `SG-MOE`, `IN-CBSE`. Hậu tố `-affiliated` = đơn vị trực thuộc (viện, trung tâm) đồng tổ chức hoặc chỉ có nguồn thứ cấp "được Bộ phê duyệt" — **không tính là listed**. Hậu tố `-negative` = văn bản cảnh báo/không công nhận | Cổng bộ/sở, luatvietnam, moe.gov.cn |
| A3 `A3_press_independent` | Y = báo độc lập có bài về kỳ thi; P = chỉ PR/đăng lại; N = không tìm thấy | Tuổi Trẻ, VnExpress, ST, SCMP… kiểm tra nhãn "tài trợ/PR" |
| A3 `A3_kind` | Chỉ khi A3=Y. `investigative` = bài điều tra/phân tích/đặt câu hỏi về phí, giám sát, "quốc tế" (vd. giaoduc.net.vn 28/10/2025); `coverage` = đưa tin kết quả/sự kiện bằng lời toà soạn; `PR` = nội dung tài trợ/thông cáo. Báo nhà nước phân loại theo **loại bài**, không theo sở hữu. Lý do: trong thời đại rác thông tin, "được nhắc tới" ≠ "được kiểm chứng" (A3 AUC 0.72 vì báo đưa tin cả kỳ thi tier D) | Cùng nguồn A3 |
| A4 | = P3 | |

## 3. Flags — góc nhìn pháp lý và bảo vệ trẻ em (tham vấn `tu-van-phap-luat`)

Flag = **sự kiện quan sát được + URL**, mỗi flag +4 risk, trần 12. Không ghi kết luận pháp lý; ghi hành vi. Cơ sở pháp lý VN dùng để đặt tên flag, không dùng để chấm điểm pháp lý.

| Flag | Hành vi quan sát được | Móc pháp lý VN (để reviewer thấy tính thời sự) |
|---|---|---|
| F1 `fee-via-school` | Thu phí qua giáo viên/trường, hoặc trường "vận động" tham gia | **CV 5922/BGDĐT-GDPT (3/9/2026)**: cuộc thi phối hợp DN "không huy động kinh phí, không gây áp lực tham gia đối với học sinh và cha mẹ" |
| F2 `award-as-kpi` | BTC công bố **bảng xếp hạng/số giải theo trường, phòng, tỉnh** hoặc mời trường dùng kết quả làm "thành tích thi đua". Câu chung chung kiểu "đạt thành tích tốt" **không** đủ — phải có số giải gắn với đơn vị | CV 5922: "không dùng số lượng giải thưởng làm căn cứ đánh giá thi đua" |
| F3 `intl-claim-unverifiable` | Tự xưng "Olympic quốc tế / international" nhưng ≤ 3 quốc gia thật hoặc không có kết quả đa quốc gia | Luật Quảng cáo sửa đổi 75/2025/QH15 + NĐ 342/2025 (nội dung quảng cáo gây nhầm lẫn) |
| F4 `child-data-no-consent` | Form đăng ký thu dữ liệu học sinh < 16 (ảnh, ngày sinh, trường) không có mục đồng ý của cha mẹ/người giám hộ, không có chính sách bảo vệ dữ liệu | Luật Trẻ em 2016 (Điều 1: < 16 tuổi; quyền bí mật đời sống riêng tư); NĐ 13/2023/NĐ-CP (dữ liệu cá nhân trẻ em, đồng ý của cha mẹ) |
| F5 `no-refund-terms` | Không có điều khoản hoàn phí/huỷ khi thi online lỗi, hoặc phí không hoàn trong mọi trường hợp | Luật Bảo vệ quyền lợi NTD 2023 (điều khoản bất lợi) |
| F6 `personal-bank-account` | Phí chuyển vào tài khoản cá nhân, không phải pháp nhân | Bằng chứng pháp nhân (S1) |

Flag không phải là kết luận vi phạm; paper chỉ báo cáo tần suất flag theo tier.

## 4. Hard gates (từ hr-ai R1 "điểm liệt")

- **Floor A**: A1 = Y (kỳ thi liên minh/đội tuyển).
- **Cap C**: S1 ∈ {private, opaque} ∧ S4 > 50 ∧ S6 = N.
- **Cap B- (child-protection gate)** — khai báo v1, `CHILD_GATE_ACTIVE = False` trong script: F4 hoặc F6 xuất hiện → không lên quá B-. Lý do: bảo vệ trẻ em là ngưỡng, không phải trọng số. Bật (v1.1) khi F4/F6 đã được thu thập cho toàn bộ VN-active (đang chạy, `data/patch-flags-vn.json`) và ≥ 5 record có F4 — nếu ít hơn, giữ inactive và báo cáo số lượng thật.

Quy tắc scope kèm gate: TV game show (Đường lên đỉnh Olympia) không phải kỳ thi → loại (`EXCLUDE_IDS`); `multi` đổi tên `multi-academic` và giữ.

## 5. Nghi thức kiểm định bất biến (chạy trước khi nộp bài)

1. Chọn **probe set 20 record**: 10 tier S/A, 10 tier C/D từ run hiện tại, giấu tier.
2. Chấm bằng **3 agent khác nhau** (Sonnet, Opus, 1 model ngoài Anthropic) + 1 người, mỗi record 1 context, input chỉ {id,name,website}.
3. Đo: κ Fleiss từng field enum; ICC cho award_rate; **tier agreement ±1 bậc**. Ngưỡng: κ ≥ 0.7 mỗi field; tier ±1 ≥ 90 %.
4. Field κ < 0.7 → sửa descriptor + thêm ví dụ PASS/FAIL, chấm lại; ghi log thay đổi trong `coding-manual-changelog` (mục 7).
5. Báo cáo bảng κ trong paper §4; nếu không đạt, báo cáo trung thực (kết quả âm vẫn là kết quả).

Hiện thực (2026-09-15): probe set cố định `data/probe-set-20.json` (seed 20260915; 10 S/A + 9 C/C-/D + một kỳ thi đưa vào theo thiết kế); evidence pack đóng băng `data/probe-evidence/<id>.json` (≤ 6 trang, HTML stripped, 5k ký tự/trang) để mọi judge đọc **cùng một input**; `src/var_rating/probe/score_llm.py <model>` gọi qua gateway 9router (OpenAI-compatible, key từ env `NINE_ROUTER_KEY`), 1 record = 1 request, temperature 0, JSON-only; `src/var_rating/invariance.py` → `output/invariance-summary.json` (Fleiss κ mỗi field enum, % within-tolerance cho award/countries, tier pairwise exact/±1, tier vs pipeline). Judge dự kiến: `kr/claude-opus-5`, `ag/gemini-3.8-flash-high`, `kr/gpt-5.6-sol`.

Kết quả vòng lặp hiệu chỉnh (2026-09-15, Opus vs Sonnet, agent judge trên cùng evidence pack; Gemini qua 9router chờ user chạy):

| Field | κ r1 (v1.0.1) | κ r2 (v1.1) | Ghi chú r2 |
|---|---|---|---|
| organiser_type | 0.574 | **0.704** | 3 lệch còn lại: federation/opaque/private khi có tên chủ thể nhưng không nêu pháp nhân (aimo, regeneron-sts, genius-olympiad) → tie-break v1.2 |
| entry_mode | 0.772 | 0.772 | — |
| fee_model | 1.0 | 1.0 | — |
| jury_published | −0.102 | κ không xác định, **đồng thuận 100 %** (20/20 = N) | v1.1 loại board/advisory/welcome khỏi jury |
| results_archive | 0.205 | **1.0** | v1.1: Wikipedia table đếm, aggregate/login không đếm |
| award_rate (±10) | — | 100 % (3 cặp số) | icho 67 vs 73: HM tính trên non-medalist — cần chốt mẫu số |
| countries (±5) | — | 100 % (8 cặp) | — |
| tier ±1 pairwise | 70 % | **85 %** | chưa đạt 90 %; cả 3 lệch do organiser_type |

Round 3 (2026-09-16, v1.2, 3 rater: `ag/gemini-3.7-flash-high` + `glm-5.3-flash` qua API, `claude-sonnet-5` qua subagent; Opus bỏ theo yêu cầu 15/9):

| Field | κ r3 | % đồng thuận | pass |
|---|---|---|---|
| organiser_type | 0.795 | 80 | ✅ |
| entry_mode | 0.795 | 80 | ✅ |
| fee_model | 0.93 | 95 | ✅ |
| jury_published | vô định | 100 (20/20 N) | ✅ |
| results_archive | 0.608 | 85 | ❌ |
| award_rate ±10 | — | 100 (9 cặp) | ✅ |
| countries ±5 | — | 100 (24 cặp) | ✅ |
| tier ±1 pairwise | — | Gemini–Sonnet 85 · Gemini–GLM 85 · Sonnet–GLM 90 | ❌ (cần ≥ 90 mọi cặp) |

4 record lệch tier r3 và lỗ hổng descriptor tương ứng (→ v1.3): asmo-goa (Sonnet đọc "Ban Tổ chức ASMO Quốc tế" = Committee → federation; cần loại *organising committee* khỏi tie-break, chỉ standing governing body), genius-olympiad ("highly selective application" → selective vs null; cần nói rõ selective = vòng loại do bên thứ ba/quốc gia, application của BTC không tính), simoc (Gemini lấy "30 countries" từ about page → countries=30 → mất F3 → B; cần cấm số từ trang about/marketing của BTC dù có số cụ thể), regeneron-sts (GLM archive Y từ testimonial finalist; cần "bảng/danh sách tên+giải ≥ 2 năm, testimonial không tính").

Nguyên nhân r1 thất bại: instruction xung đột ("else N" vs "null khi không quote được") + descriptor thiếu ví dụ loại trừ. v1.1 tách field thành (A) absence-codable (không bao giờ null) và (B) evidence-only (null khi không quote được); F3 chuyển thành flag suy ra cơ học từ tên + countries.

Lưu ý thiết kế: judge **không có web** — cố ý. Tách "thu thập" (agent có web, có thể khác nhau) khỏi "chấm" (judge trên cùng evidence); paper báo cáo κ của bước chấm; sai khác do thu thập được đo riêng qua completeness.

## 6. Narrative cho bài nộp (tham vấn `narrative`: một câu hỏi trung tâm)

**Câu hỏi**: *Có thể xây một bộ lọc mở, bất biến theo agent, tách kỳ thi học thuật đáng tin khỏi kém tin cậy chỉ bằng tín hiệu quan sát được — và kiểm chứng bằng neo thể chế giữ ngoài — hay không?*

Phễu → gap → trả lời:
1. Bùng nổ "cuộc thi quốc tế" trả phí; CV 5922 (3/9/2026) yêu cầu Sở "rà soát, lựa chọn" nhưng **không có công cụ rà soát**; phụ huynh đối mặt rác thông tin.
2. Gap: bảng xếp hạng hiện có (JST, Yale/Vandy list) là opinion, không tái lập, không có VN.
3. VAR: taxonomy anchor–signal, 194 kỳ thi, pipeline LLM-agent thu thập có nguồn, score đóng băng, 2-D tier.
4. Kiểm chứng: AUC vs A1 = 0.94 (non-federation 0.92), vs 1-rule 0.79; A2/A3 khi có đủ; κ agent-invariance (mục 5).
5. VN: 54 kỳ thi, phân bố tier, 3 mạng lưới thương mại, khuyến nghị cho Sở dưới CV 5922.
6. AI là **bạn đồng hành** của phụ huynh/Sở: công cụ mở, ai chạy cũng ra gần nhau — đó là điều kiện để tin.

Test câu-đầu-đoạn: mỗi đoạn Results phải trả lời một mảnh của câu hỏi trên; thí nghiệm không phục vụ câu hỏi (vd. so sánh weights) → phụ lục.

## 7. Changelog

- v1 (2026-09-15): khởi tạo từ 194 record; sửa A1 cho private (dr-ct, bebras); A4 = 0 coi như chưa đếm; thêm F1–F6 theo CV 5922, NĐ 13/2023, Luật QC 2025.
- v1.0.1 (2026-09-15, quyết định Q1–Q7 trong `decisions-v1-open-questions.md`): `-affiliated` cho A2 (A2 AUC 0.882→0.915); `A3_kind`; child gate khai báo inactive; loại Olympia (193 record); `multi-academic`; một record giữ trong probe set theo thiết kế; judge qua 9router (Claude/Gemini/GPT); F2 siết descriptor (phải có số giải gắn đơn vị).
- v1.1 (2026-09-15, sau round 1 κ): `data/probe-judge-instruction.txt` chia (A) absence-codable / (B) evidence-only; owner ≠ host; federation gồm standing board/statutes; jury ≠ board/advisory/welcome; archive gồm Wikipedia table, loại aggregate/login; award_rate = tổng band quota; countries chỉ từ results/report; F3 suy ra cơ học (`add_derived_flags`), judge không xuất F3. Round 1 lưu tại `data/probe-round1/`.
- v1.2 (2026-09-15, sau round 2 κ): tie-break `organiser_type` khi có tên chủ thể nhưng không nêu pháp nhân — Society/Union/Association/Federation/Board/Committee/Council → federation, Foundation → nonprofit, hậu tố công ty hoặc gọi là company/centre/training/academy/education hoặc nêu chủ cá nhân → private, còn lại → opaque. Test báo thêm `pct_agree` (κ không xác định khi đồng thuận tuyệt đối → pass nếu 100 %).

- v1.2 kết quả (2026-09-16): round 3 với 3 rater ngoài Opus — 3/5 field κ ≥ 0.7, `jury_published` đạt 100 % (κ không xác định), `results_archive` 0.608, tier ±1 85–90 %. Judge script: thêm UA header (tunnel chặn Python-urllib), gom SSE stream, tắt thinking cho GLM (`thinking.type=disabled`), content rỗng = lỗi để resume chấm lại. Rater đổi: Opus → GLM-5.3-flash (z.ai) theo yêu cầu.
- v1.3 (đề xuất, chưa áp): 4 sửa descriptor từ r3 (organising committee ≠ federation; selective = vòng loại bên thứ ba; countries cấm trang about BTC; archive cấm testimonial) + 5 tiêu chí phụ S8–S12 (website riêng, liên hệ đầy đủ, báo điểm, phúc tra, xem lại bài).

## Câu hỏi chưa giải quyết

1. `medal` fee_model chưa có record nào — giữ hay gộp vào `travel`?
2. Chốt bảng κ cho paper ở round 3 (v1.2, có 1 field và 2 cặp tier chưa đạt — báo cáo trung thực) hay chạy round 4 với v1.3? Round 4 tốn ~20 API call × 2 + 4 subagent Sonnet.
3. `award_rate_pct` khi HM tính trên non-medalist (icho): quy ước mẫu số = round-1 entrants (73) hay tính lại (67)? Đề xuất: giữ "tổng band như công bố" (73) để cơ học.
4. S8–S12: thu bằng agent có web cho 20 probe + 54 VN trước, hay thu luôn cả 193? Đề xuất: 74 record trước, đo AUC tăng thêm vs A1, rồi quyết định weight.
