# Bộ plugin nghiên cứu và kỹ thuật (bản dùng nội bộ, 28/11/2026)

Bộ này gồm 5 plugin, 59 skill và 43 script Python. Chỉ dùng trong nhóm, không đăng công khai. Dùng được với Claude (Code, Cowork, Desktop, claude.ai), Antigravity, Gemini CLI và các agent đọc chuẩn Agent Skills (Codex, Cursor, GitHub Copilot, Windsurf, Kiro, Cline).

| Plugin | Phiên bản | Số skill | Dùng cho |
|---|---|---|---|
| vn-research-design-kit.plugin | 0.8.16 | 14 | Viết bài báo và luận văn, văn phong khoa học tiếng Việt, slide và poster, kịch bản và storyboard video, kiểm chứng trích dẫn (gồm bài bị rút, expression of concern, đính chính), tra văn bản pháp luật, thể thức Nghị định 30/2020, bỏ ký tự AI |
| research-methods-kit.plugin | 0.4.17 | 12 | Câu hỏi và thiết kế nghiên cứu, cỡ mẫu, bộ công cụ, đạo đức, kế hoạch phân tích, tổng quan hệ thống, thẩm định chất lượng và đọc kỹ một bài theo ba lượt, bản đồ trích dẫn, tự tải toàn văn bài báo |
| eng-product-kit.plugin | 0.7.13 | 18 | Thiết kế agent và harness, dữ liệu, MLOps, DevOps, bảo mật, BA và quản lý dự án, tài chính dự án công nghệ |
| architecture-design-kit.plugin | 0.2.17 | 7 | Sơ đồ kiến trúc, sơ đồ tĩnh nhiều loại, sơ đồ tương tác, C4, ADR, onboarding codebase, sơ đồ trạng thái pipeline |
| ai-leadership-governance-kit.plugin | 0.1.10 | 8 | Quản trị và tuân thủ AI, kiểm toán AI, an toàn AI, sự cố AI, chiến lược AI, đào tạo năng lực AI |

## Trong thư mục

- 5 file `.plugin`: bản cho Claude.
- `unpacked/` (trong file zip) hoặc `plugins/` (trong repo): 5 thư mục plugin đã giải nén. Mỗi thư mục đọc được theo ba định dạng cùng lúc:
  - Claude plugin (`.claude-plugin/plugin.json`);
  - Agent Plugins 1.0.0 (`plugin.json` ở gốc có `$schema`), cho Antigravity, Codex, ChatGPT, Cursor, Copilot, VS Code, Kiro;
  - Gemini CLI extension (`gemini-extension.json`).
  Riêng vn-research-design-kit có thêm `rules/AGENTS.md` (plugin rule cho Antigravity) và `GEMINI.md` (quy tắc nhà cho Gemini CLI).
- `AGENTS.md`: quy tắc nhà, để chép vào agent không có hook.
- `install.ps1` (Windows), `install.sh` (macOS, Linux): cài cho từng agent, xem bảng ở mục Agent khác.
- `make_skill_zips.py`: tạo mỗi skill một file ZIP để tải lên claude.ai, và in ra skill nào cần tải kèm skill nào.
- `requirements.txt`: thư viện Python và các phần mềm cần cài riêng.

## Yêu cầu chung

1. Python 3.11 đến 3.13. Claude gọi `python3`; script cài cho Antigravity tự dò `python`, `py -3` (Windows) hoặc `python3` (macOS, Linux).
2. Thư viện: `python -m pip install --user -r requirements.txt`. Cần xuất PNG cho sơ đồ hoặc slide thì cài thêm `python -m playwright install chromium`. OCR bản scan cần Tesseract có dữ liệu tiếng Việt.
3. Tuỳ chọn: biến môi trường `MAILTO` (email cho Unpaywall khi tải toàn văn), `OPENALEX_API_KEY` (bản đồ trích dẫn), `S2_API_KEY` (Semantic Scholar).
4. Connector nên có trong Claude: PubMed, bioRxiv, Clinical Trials; Canva; BioRender (chỉ dùng gói free).

## Cài cho Claude

1. Claude Code, Cowork, Desktop: gửi từng file `.plugin` vào một cuộc trò chuyện với Claude, bấm nút cài đặt trên thẻ xem trước. Người đã cài bản riêng trước đây của bộ nghiên cứu (cùng tên skill với vn-research-design-kit) nên gỡ bản đó trước, kẻo trùng tên skill.
2. claude.ai trên web, khi không cài được plugin: chạy `python make_skill_zips.py` (đọc các dòng "also upload" cuối kết quả) (tạo thư mục `skill-zips/`, mỗi kit một thư mục con), rồi vào Customize, Skills, Upload a skill và tải từng ZIP cần dùng. Skill tải lên chỉ thuộc tài khoản của người tải; muốn chia sẻ cho cả nhóm cần gói Team hoặc Enterprise. Skill tải lẻ không có hook quy tắc nhà, và skill nào trỏ sang file của skill khác trong cùng kit thì cần tải cả skill đó.

## Cài cho Antigravity

1. Windows: mở PowerShell tại thư mục này, chạy `.\install.ps1 -Target antigravity -InstallDeps`. macOS, Linux: `bash ./install.sh antigravity` rồi cài thư viện như trên.
2. Script làm hai việc:
   - chép 5 thư mục trong `unpacked/` vào `~/.gemini/config/plugins/`;
   - đăng ký hook quy tắc nhà (mục `vn-house-rules`) vào `~/.gemini/config/hooks.json`, dùng đường dẫn tuyệt đối tới `hooks/agy_hooks.py` của plugin đã cài. File cũ được sao lưu thành `hooks.json.bak-...`; các hook khác trong file được giữ nguyên.
3. Lý do phải đăng ký riêng: Antigravity IDE nạp `hooks.json` nằm trong plugin nhưng không chạy nó (đã kiểm trên agy 1.4.8, Windows 11, ngày 26/11/2026). Hook đặt trong `~/.gemini/config/hooks.json` thì chạy cho cả App, CLI và IDE.
4. Trong Antigravity: Ctrl+Shift+P, chọn Developer: Reload Window, rồi mở cuộc trò chuyện mới.
5. Kiểm tra:
   - Customizations hoặc danh sách plugin cho thấy vn-research-design-kit có 1 rule.
   - Nhờ agent tạo file `thu.md` có một dấu gạch dài: lần ghi phải bị chặn với lý do "House rule 5". Sau đó xoá file thử.
6. Muốn quy tắc nhà còn được đưa vào đầu mỗi phiên (thêm một lớp nữa, tốn thêm vài trăm token mỗi phiên): `.\install.ps1 -Target antigravity -SessionRules`, hoặc `SESSION_RULES=1 bash ./install.sh antigravity`.
7. Gỡ hook: `.\install.ps1 -Target remove-hooks` hoặc `bash ./install.sh remove-hooks`.

Hook kiểm gì:
- Chặn lần ghi file `.md`, `.txt`, `.html`, `.csv` nếu phần chữ mới có ký tự kiểu AI. Lý do chặn hiện cho agent để sửa rồi ghi lại.
- Không kiểm file skill, file cấu hình agent và file tên có `.verbatim.` (bản sao văn bản chính thức hoặc mẫu của người dùng phải giữ nguyên dấu).
- Chỉ đọc phần lệnh ghi file, không đọc tin nhắn của người dùng.

## Gemini CLI

1. `bash ./install.sh gemini` hoặc `.\install.ps1 -Target gemini`: chép 5 thư mục vào `~/.gemini/extensions/`. Cách chính thức tương đương: `gemini extensions install <đường dẫn tới unpacked/tên-kit>`.
2. Kiểm tra bằng `gemini extensions list` và lệnh `/skills` trong phiên.
3. Quy tắc nhà đi theo `GEMINI.md` của vn-research-design-kit dưới dạng ngữ cảnh. Gemini CLI chưa có hook chặn ghi file trong bộ này.

## Agent khác

Script chép thư mục skill vào thư mục skill cấp người dùng của từng agent:

| Agent | Lệnh macOS, Linux | Lệnh Windows | Thư mục đích |
|---|---|---|---|
| Đọc chuẩn chung `~/.agents/skills` | `bash ./install.sh agents` | `.\install.ps1 -Target agents` | `~/.agents/skills` |
| Codex | `bash ./install.sh codex` | `.\install.ps1 -Target codex` | `~/.codex/skills` |
| Cursor | `bash ./install.sh cursor` | `.\install.ps1 -Target cursor` | `~/.cursor/skills` |
| GitHub Copilot | `bash ./install.sh copilot` | `.\install.ps1 -Target copilot` | `~/.copilot/skills` |
| Windsurf | `bash ./install.sh windsurf` | `.\install.ps1 -Target windsurf` | `~/.codeium/windsurf/skills` |
| Kiro | `bash ./install.sh kiro` | `.\install.ps1 -Target kiro` | `~/.kiro/skills` |
| Cline | `bash ./install.sh cline` | `.\install.ps1 -Target cline` | `~/.cline/skills` (chưa kiểm trên máy thật) |
| Claude Code (không dùng plugin) | `bash ./install.sh claude` | `.\install.ps1 -Target claude` | `~/.claude/skills` |

Lưu ý:
- Chỉ cài vào một thư mục cho mỗi agent. Một số agent đọc nhiều thư mục (Cursor và Copilot đọc cả thư mục skill của Claude), cài trùng sẽ thấy mỗi skill hai lần.
- Chỉ cài kit cần dùng: `KITS="research-methods-kit vn-research-design-kit" bash ./install.sh codex`, hoặc `.\install.ps1 -Target codex -Kits research-methods-kit,vn-research-design-kit`. Tổng tên và mô tả của 58 skill khoảng 36.000 ký tự, trong khi Codex chỉ dành khoảng 2% context hoặc 8000 ký tự cho danh sách skill; cài cả 5 kit thì phần lớn mô tả sẽ bị cắt.
- Skill chép riêng không mang theo hook: chép nội dung `AGENTS.md` vào file quy tắc của dự án hoặc của agent.
- Có thể mở thư mục này làm workspace; agent đọc `unpacked/<plugin>/skills/<skill>/SKILL.md` và chạy script trong `scripts/`.

## Cập nhật tự động

Cách này cần quyền đọc repo `hwngkm/HUPH_Plugins` (chủ repo mời làm collaborator) và thông tin đăng nhập git lưu sẵn trên máy: `gh auth login`, rồi `gh auth setup-git`.

Claude Code:
1. Trong phiên: `/plugin marketplace add hwngkm/HUPH_Plugins`, rồi `/plugin install vn-research-design-kit@vn-agent-kits` (tương tự cho kit khác).
2. Bật tự cập nhật: `/plugin`, mục Marketplaces, chọn vn-agent-kits, chọn Enable auto-update. Mặc định tính năng này tắt với marketplace không phải của Anthropic.
3. Cập nhật tay: `/plugin marketplace update vn-agent-kits`.

Cowork, Claude Desktop:
- Gói Team hoặc Enterprise: owner vào Organization settings, Plugins & skills, Marketplaces, chọn Sync from GitHub với repo này và để Automatic sync bật; thành viên nhận bản mới khi repo đổi.
- Gói cá nhân: trang Plugins có Add marketplace theo URL repo; Cowork kiểm bản cập nhật từ marketplace đó. Với repo riêng tư, việc này chưa thử [TBD].

Codex (cập nhật khi khởi động) và GitHub Copilot CLI, VS Code (cập nhật hằng ngày), theo cách repo mattpocock/skills đã kiểm trên Codex 0.161.0; với repo riêng tư của nhóm chưa thử [TBD]:
1. Codex: `codex plugin marketplace add hwngkm/HUPH_Plugins`, rồi `codex plugin add vn-research-design-kit@vn-agent-kits` (tương tự cho kit khác). Chỉ cài kit cần dùng vì Codex dành khoảng 8000 ký tự cho danh sách skill.
2. Copilot CLI: `copilot plugin marketplace add hwngkm/HUPH_Plugins`, rồi `copilot plugin install vn-research-design-kit@vn-agent-kits`. Bật tự cập nhật một lần trong `~/.copilot/settings.json`: `{"extraKnownMarketplaces": {"vn-agent-kits": {"source": {"source": "github", "repo": "hwngkm/HUPH_Plugins"}, "autoUpdate": true}}}`.
3. VS Code: lệnh Chat: Install Plugin From Source, nhập `https://github.com/hwngkm/HUPH_Plugins`.
4. Đã cài theo cách này thì không chép skill bằng `install.sh` nữa, kẻo mỗi skill hiện hai lần.

Antigravity, Gemini CLI, Cursor, Windsurf, Kiro, Cline:
1. Clone repo: `gh repo clone hwngkm/HUPH_Plugins`, rồi cài như các mục trên bằng `install.sh` hoặc `install.ps1` trong thư mục clone.
2. Cập nhật một lần: `bash ./install.sh update antigravity` hoặc `.\install.ps1 -Target update -Then antigravity` (kéo bản mới rồi cài lại đích đó).
3. Tự cập nhật hằng ngày lúc 09:17: `bash ./install.sh auto-update antigravity` (thêm một dòng crontab) hoặc `.\install.ps1 -Target auto-update -Then antigravity` (tạo Scheduled Task `vn-agent-kits-auto-update`). Gỡ: `auto-update off` hoặc `-Then off`.

Người không có quyền repo vẫn dùng file zip như các mục trên; bản zip mới được tạo trong `dist/` mỗi lần build.

## Quy tắc nhà

1. Không biết thì ghi chưa kiểm chứng hoặc [TBD], không đoán.
2. Mọi số liệu, trích dẫn, căn cứ pháp lý phải có nguồn kiểm tra được; văn bản pháp luật Việt Nam tra lại tại thời điểm dùng.
3. Kiểm chứng bằng nguồn ngoài, không đọc lại bản nháp của chính mình.
4. Thể thức chuẩn: Nghị định 30/2020/NĐ-CP cho văn bản hành chính, Nghị định 78/2025/NĐ-CP cho văn bản quy phạm, hướng dẫn của trường hoặc tạp chí cho văn bản học thuật; tài liệu tham khảo theo Vancouver nếu không có yêu cầu khác.
5. Không dùng ký tự kiểu AI trong sản phẩm (gạch dài, mũi tên, chấm giữa, dấu ba chấm liền, emoji).

## Giới hạn cần biết

- Tải toàn văn chỉ từ nguồn truy cập mở hợp pháp. Bài đóng được báo là đóng, kèm tóm tắt nếu có.
- Bài tạp chí Việt Nam không có DOI sẽ không có cờ thu hồi hay đính chính.
- Lớp chữ của PDF cũ có thể sai số mũ, công thức, ô bảng và tiêu đề chữ hoa. Khi các chi tiết này quan trọng, xem lại trên ảnh trang.
- Màu và font mặc định của slide, poster và sơ đồ là bảng màu chung của nhóm, xem `skills/scientific-visual-design/references/house-palette.md`. Sự kiện hoặc đơn vị có nhận diện riêng thì dùng nhận diện đó.
- Trên Antigravity, file Word và PowerPoint không được hook kiểm (hook chỉ đọc được chữ của file văn bản); chạy vn-output-hygiene trước khi gửi.

## Kiểm tra trước khi đóng gói (26/11/2026)

- Lệnh `claude plugin validate` chạy cho 5 plugin và cho 5 thư mục trong `unpacked/` (sau khi thêm file của định dạng khác): đều đạt.
- 59 skill đạt kiểm tra theo đặc tả Agent Skills (trường frontmatter cho phép, tên, độ dài mô tả, tên thư mục); không có tên skill trùng giữa các kit.
- `plugin.json` ở gốc mỗi thư mục đạt JSON Schema chính thức của Agent Plugins 1.0.0.
- 43 script: biên dịch được trên Python 3.11, 3.12 và 3.13, chạy `--help` không lỗi; script của 7 skill có phép thử ngoại tuyến (`tools/run_tests.py`), 11 skill còn chờ (`tests/PENDING.txt`).
- `install.sh` chạy thử 10 đích trên thư mục HOME giả: mỗi đích có đủ 58 skill, đích Antigravity đăng ký và gỡ được hook; `make_skill_zips.py` tạo 58 ZIP, giải nén ra đều đạt kiểm tra skill. Skill lấy từ dự án ngoài có file giấy phép ngay trong thư mục skill.
- `install.ps1` chưa chạy thử được ở đây. Chưa cài thử trên Codex, Cursor, Copilot, Gemini CLI, Windsurf, Kiro, Cline thật.
- Định tuyến skill qua nhiều vòng kiểm độc lập; vòng gần nhất 30 yêu cầu mới, 29 đúng, 1 hoà, 0 sai, ca hoà đã sửa.
