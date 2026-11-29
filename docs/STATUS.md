# Tình trạng bộ plugin (cập nhật 29/11/2026)

Bản đầy đủ hơn nằm ở project claude.ai "Xây dựng plugin cá nhân" (claude/plugin-status.md). Phiên tự cải tiến hằng tuần ghi kết quả vào file này.

## Phiên bản

| Plugin | Nguồn (src/) | Bản build (plugins/) |
| vn-research-design-kit | 0.8.16 | 0.8.16 |
| research-methods-kit | 0.4.18 | 0.4.18 |
| eng-product-kit | 0.7.13 | 0.7.13 |
| eng-product-kit | 0.7.11 | 0.7.11 |
| ai-leadership-governance-kit | 0.1.10 | 0.1.10 |
| ai-leadership-governance-kit | 0.1.8 | 0.1.8 |

Version vn = kim với minor + 1, giữ patch.

## Quyết định đã chốt

- Chỉ chủ repo và thành viên nội bộ dùng, không phát hành công khai.
- BioRender chỉ dùng gói free; Servier không gọi bằng script.
- Không chép code GPL/AGPL. Repo MIT hoặc Apache: học ý tưởng, tự viết, ghi nguồn.
- Tải toàn văn chỉ từ nguồn truy cập mở hợp pháp; không Sci-Hub, LibGen.
- Agent Plugins 1.0.0, chưa 1.1.0 (lý do trong docs/WATCHLIST.md).
- Sửa skill theo vòng tự cải tiến (Weng 2026), quy trình trong docs/SELF-IMPROVEMENT.md.

## Kiểm định định tuyến

- Vòng 4 đến 10: 45, 50, 60, 50, 40, 24, 30 câu mới; vòng gần nhất 29 OK, 1 hoà, 0 sai.
- Vòng 16 và 17: chấm lại sau sửa, 8/8 và 5/5 OK.
- Vòng 11 (27/11/2026): 48 ca do agent độc lập viết (40 ca ranh giới) và 24 ca mới cho 28 skill được tỉa; mỗi lượt chấm là một agent mới chỉ đọc tên và mô tả; dữ liệu trong docs/evals/2026-11-27.

## Nhật ký sửa mô tả (dự đoán và kết quả)

| Ngày hoặc vòng | Sửa | Dự đoán | Kết quả |
|---|---|---|---|
| 8 | statistical-analysis-plan nhận làm sạch file .xlsx/.csv | ca làm sạch file khảo sát chuyển sang SAP | đúng (vòng 9) |
| 9 | thêm "for analysis"; xlsx giữ gộp và đổi dạng sheet không phân tích | ca gộp sheet về xlsx, ca có phân tích ở lại SAP | giữ |
| 8 | thêm "bài bị rút", "retracted" cho literature-network-map | ca kiểm bài bị rút về literature-network-map | thay ở vòng 10 |
| 10 | claim-verification nhận bài bị rút, expression of concern, đính chính | danh mục tài liệu về claim-verification, bản đồ về literature-network-map | đúng 4/4 ca |
| 10 | fulltext-retrieval nhận tách PDF cả số, kể cả file đính kèm | ca PDF cả số đính kèm hết hoà | đúng 3/3 ca |
| 16 | script bản đồ đánh dấu thu hồi, EoC, đính chính; bỏ trigger "retracted node" | bản đồ về literature-network-map, danh mục hoặc một bài về claim-verification | đúng 8/8 ca |
| 17 | research-quality-appraisal thêm "đọc kỹ bài này", "three-pass reading" | RoB trong tổng quan ở lại systematic-review-workflow; link bài đi fulltext-retrieval trước | đúng 5/5 ca |
| 27/11/2026 | thêm session-handoff và which-skill dạng user-invoked (disable-model-invocation) | danh sách skill model-invoked giữ 36.274 ký tự; build chặn router thiếu tên skill | đúng: 36.274 ký tự, xoá thử sustainable-ai khỏi router thì build dừng |
| 27/11/2026, vòng 11 | tỉa 28 mô tả dài nhất theo mỗi nhánh một trigger, giữ mọi câu trỏ ranh giới; giữ lại retracted, expression of concern (vòng 10) và three-pass reading (vòng 17) | danh sách skill model-invoked giảm khoảng 15%, không ca nào rơi | đúng: 36.274 còn 30.501 ký tự; 48 ca cũ 48/48 trước và sau; 24 ca mới 24/24 trước và sau (docs/evals/2026-11-27) |
| 28/11/2026 | thêm tests/ và tools/run_tests.py (phép thử ngoại tuyến cho script, cổng build: skill có scripts/ phải có test hoặc nằm trong tests/PENDING.txt, danh sách chỉ được giảm); house rule 7 (lời người dùng đặt phạm vi), áp vào research-manuscript-orchestrator | build dừng khi thêm script mới không có test; yêu cầu sửa một phần chỉ chạy giai đoạn liên quan | cổng chạy: 28 phép thử qua, 5/16 skill có script đã có test, 11 chờ |
| 28/11/2026 | check_manifest.py (research-manuscript-orchestrator: khai báo file đầu ra trước lượt làm, kiểm tồn tại, mới, vượt ngưỡng byte); docs/evals/SCENARIOS.md (8 kịch bản eval hành vi, chạy bản cũ và mới); phan-bien-doc-lap-slide thêm thang điểm, ngưỡng, trượt tự động, chỗ cho ảnh mốc; fulltext-retrieval phân loại lookup_error; slide-infographic-vi thêm references/story-spec.md (một ý chính, ba mạch kể, SPEC bằng số, mặc định cần tránh, video) | build và test đều qua; kịch bản S1 đến S8 chưa chạy bằng agent (lần chạy đầu cần chủ repo duyệt chi phí) | 33 phép thử qua; S1 đến S8 [TBD] |
| 28/11/2026 | sample-size-calculation tổng hợp tài liệu ĐH YTCC 2020 (Hoàng Văn Minh, Lưu Ngọc Hoạt): script thêm mean-test, prop-test, mcnemar, survival, diagnostic, noninf, equiv, --or, --null-p2, mean --relative, số cụm khi có --icc --m; references/huph-2020-sampling-manual.md (quy ước, RDS, TLS, ví dụ sai trong tài liệu) | các ví dụ đúng của tài liệu được script tái lập; ví dụ sai (McNemar, sống còn, tương đương, không kém hơn) có số đúng | 18 phép thử của skill qua; ví dụ đúng khớp 14/14 |

## Pháp lý đã đối chiếu bản chính thức

- Nghị định 392/2026/NĐ-CP, Chương VII (Điều 42 đến 47), Điều 48, Điều 49 khoản 3: Công báo số 566 ngày 30/10/2026, trang 77 đến 81. Kiểm lại 28/11/2026: Điều 42, 45 và 49 khoản 3 khớp; tên của 392 không nhắc 356 nên tra theo tên dễ bỏ sót.
- Nghị định 356/2025/NĐ-CP bản gốc, Điều 19 khoản 4 đến 6: vbpl.moj.gov.vn.

## Bài học

- Không dùng "<" trần khi thay ký tự trong SVG; không thay tên riêng trong code.
- Không chạy code repo tải từ ngoài.
- f-string lồng cùng loại ngoặc kép chỉ chạy từ Python 3.12: kiểm parse trên 3.11.
- Hook đóng gói trong plugin không chạy trên Antigravity IDE: đăng ký hook toàn cục.
- Dấu | trong ô bảng markdown tách ô kể cả trong backtick.
- Cài skill lẻ làm rơi licenses/ cấp kit: build chép giấy phép vào từng skill.
- Nội dung đổi mà không tăng version thì người dùng Claude Code không nhận bản mới.
- Đường dẫn `../<skill>/` trong SKILL.md gãy khi cài skill lẻ: build kiểm đường dẫn nằm trong cùng kit, make_skill_zips.py báo skill cần tải kèm; skill mới gọi skill khác bằng "Call the Skill tool with".
- Phép thử trên dữ liệu thật bắt được lỗi mà --help và compile không bắt (loại kiểm gõ sai, thiếu trường, regex khớp nhầm thân bài): mỗi script chính cần ít nhất một phép thử chức năng.
- PyYAML không báo khoá trùng trong frontmatter, trình cài `npx skills` thì báo: skillcheck.py kiểm khoá trùng.
- Nghị định sửa đổi gộp nhiều nghị định thường không ghi tên từng nghị định bị sửa trong trích yếu (392/2026 sửa 356/2025 ở Chương VII): tra theo số hiệu văn bản bị sửa và đọc tiêu đề chương trong bản gốc; nhận định của người dùng hay ghi chú cũ đều phải đối chiếu bản gốc trước khi sửa.

## Lịch sử phiên tự cải tiến

| Ngày | Kết quả |
|---|---|
| 26/11/2026 | Dựng repo, chưa có phiên tự động nào chạy |
| 27/11/2026 | Chạy thử từ repo (docs/trials/2026-11-27.md): 4 lớp, sửa 7 lỗi và chỗ chưa rõ |
| 27/11/2026 | Vòng 11 tỉa mô tả, chạy tay trong phiên của chủ repo, PR riêng |
| 27/11/2026 | Học từ mattpocock/skills (MIT, commit 6f7f783): user-invoked skill, router, handoff, writing-for-agents, kiểm khoá trùng, đường dẫn chéo, cài Codex và Copilot qua marketplace |
| 28/11/2026 | Eval hành vi S1 đến S9, 17 lượt agent (docs/evals/2026-11-28/RESULTS.md): bản mới đạt S1, S2, S3, S5, S6, S7, S8; S9 đạt một phần; S4 chưa thử được vì mạng chặn; không kịch bản nào lùi so với bản cũ. Cần kiểm lại trên Công báo việc Nghị định 392/2026/NĐ-CP sửa Nghị định 356/2025/NĐ-CP |
| 28/11/2026 | tools/check_registry_age.py: build nhắc các dòng trong danh mục luật quá 90 ngày chưa tra lại (chỉ nhắc, không tự sửa, không chạy theo lịch) |
| 29/11/2026 | Học từ Connected Papers (trang about, repo connectedpapers-js MIT, không chép code): literature-network-map thêm `--origin` dựng đồ thị quanh một bài gốc bằng ghép cặp thư mục cộng đồng trích dẫn, đường gần nhất tới bài gốc, origin_candidates.csv; test offline đầu tiên cho skill này; requirements thêm scipy; research-methods-kit 0.4.18 |
