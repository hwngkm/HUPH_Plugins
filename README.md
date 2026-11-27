# HUPH_Plugins

Bộ 5 plugin, 58 skill dùng chung cho Claude, Antigravity, Gemini CLI và các agent đọc chuẩn Agent Skills. Repo riêng tư, chỉ dùng trong nhóm.

## Cài và cập nhật

Xem `HUONG-DAN-CAI-DAT.md`, mục Cập nhật tự động. Ngắn gọn với Claude Code:

```
/plugin marketplace add hwngkm/HUPH_Plugins
/plugin install vn-research-design-kit@vn-agent-kits
```

Sau đó bật Enable auto-update cho marketplace vn-agent-kits trong `/plugin`.

## Cấu trúc

- `src/`: nguồn của 5 kit.
- `plugins/`: 5 kit đã build, marketplace phục vụ từ đây. Không sửa tay.
- `tools/`: build và cổng kiểm (`build_team_bundle.py`), schema Agent Plugins, script cài.
- `docs/`: tình trạng, nhật ký sửa, danh sách theo dõi, quy trình phiên tự cải tiến hằng tuần.
- `release-manifest.json`: phiên bản và mã băm nội dung từng kit; build từ chối nội dung đổi mà phiên bản không đổi.

## Phát hành

1. Sửa trong `src/`, tăng `version` của kit đã đổi.
2. `python3 tools/build_team_bundle.py` (cần Python 3.11 trở lên, PyYAML, jsonschema và Claude Code CLI).
3. Commit, mở PR, merge vào `main`. Người đã bật tự cập nhật nhận bản mới.

Phiên tự cải tiến hằng tuần chỉ mở PR, không merge; chủ repo duyệt rồi merge.
