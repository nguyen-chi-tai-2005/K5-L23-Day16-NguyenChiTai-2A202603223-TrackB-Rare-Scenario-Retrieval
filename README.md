# Day 16 · Đề B · Tìm tình huống hiếm từ mô tả

Biến mô tả tình huống thành tiêu chí để kiểm từng kết quả tìm kiếm. So sánh hai cách tìm trên cùng kho. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề B. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Viết tình huống trong `protocol.scenario` và cách xác nhận một kết quả đúng trong `protocol.verification_rule`. Chọn `image` hoặc `clip` cho `evaluation_unit`. Dùng clip nếu tiêu chí đòi bằng chứng theo thời gian.
- Điền `evidence/selected.csv` với `method=baseline` cho cách tìm đơn giản và `method=proposed` cho cách của nhóm. Dùng cùng kho và cùng `K` (số kết quả cần kiểm mỗi cách). Đánh `rank` từ 1 đến `K` cho mỗi cách.
- Kiểm thủ công từng kết quả. Điền `verified=true` nếu đúng tình huống và `false` nếu đã kiểm và kết quả sai. Một mẫu xuất hiện ở cả hai danh sách dùng cùng kết quả xác minh.
- Tính **precision@K = số kết quả đúng trong K kết quả đầu ÷ K**. Ghi tử số, mẫu số, số nhóm cảnh và một ví dụ sai. Nếu chưa xác minh đủ K, nộp các dòng đã kiểm và ghi rõ phần còn thiếu.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "B",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "clip",
    "baseline": {
      "name": "Lọc theo metadata",
      "seed": null
    },
    "proposed": {
      "name": "Tìm theo mô tả",
      "seed": null
    },
    "split_rule": "Chốt kho clip trước khi tìm.",
    "verification_rule": "Xem từng clip và xác minh người đi bộ di chuyển từ bên này sang bên kia đường.",
    "k": 2,
    "scenario": "Một người đi bộ băng qua đường."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
clip-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,clip-02,false,README.md
baseline,2,clip-03,true,README.md
proposed,1,clip-01,true,README.md
proposed,2,clip-03,true,README.md
```

Kết quả ví dụ: precision@2 của đối chứng là **1/2 (50%)** và của cách nhóm đề xuất là **2/2 (100%)**.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

- **Phạm vi bài toán:** Nhóm xây dựng quy trình tìm kiếm tình huống hiếm từ mô tả ngôn ngữ tự nhiên trên kho ứng viên cố định gồm **1.500 ảnh** trích từ tập **MS COCO `val2017`** (`pool = coco-val2017-pool1500-seed42`, đơn vị đánh giá `evaluation_unit = image`, `K = 10`). Tình huống hiếm cần truy vấn (`scenario`) là: *"Người cưỡi ngựa trên bãi biển (di chuyển trên bãi cát ven biển hoặc lội dọc mép sóng nước biển)"* (tỷ lệ xuất hiện tự nhiên cực hiếm: chỉ **4/1.500 mẫu ≈ 0,27%**).
- **Câu hỏi nghiên cứu trọng tâm & Giả thuyết thực nghiệm:**
  1. *Tìm theo tên lớp hoặc metadata có đủ không?* — **Giả thuyết & Kết luận: Không đủ.** Danh mục nhãn cố định (80 lớp của COCO chỉ có `person` và `horse`, không có lớp bối cảnh `beach`/`sand`/`ocean`) khiến việc lọc theo tên lớp trả về phần lớn ảnh sai bối cảnh (đồng cỏ, trường đua, sân đấu bò) hoặc nhiễu phân loại (ngựa đồ chơi cơ khí trong cửa hàng — mẫu `000000213547`).
  2. *Có thể tìm đúng quan hệ giữa các đối tượng trong cảnh không?* — **Giả thuyết & Kết luận:** Ngay cả khi bổ sung quy tắc không gian trên bounding box 2D cho `baseline` ($\text{IoU}$ + khoảng cách tâm người–ngựa), phép chiếu 2D vẫn nhầm lẫn quan hệ *đứng cạnh vuốt ve ngựa trong chuồng* (`000000481582`) với hành động *đang cưỡi trên lưng ngựa*. Ngược lại, mô hình ngôn ngữ–thị giác tương phản **CLIP** (`proposed`) nắm bắt tốt quan hệ ngữ nghĩa tổ hợp *(người + cưỡi + ngựa + bãi biển)* để xếp trọn 4/4 mẫu đúng lên Hạng 1–4, dù khi cạn mẫu đúng trong kho (từ Hạng 5–10) vector nhúng toàn cục vẫn bộc lộ giới hạn gán ghép quan hệ (*attribute/relation binding*) khi nhầm sang quan hệ *người cưỡi ván lướt sóng trên biển* (`000000209829`).
- **Tài liệu kỹ thuật tham khảo & lý do chọn phương pháp:**
  1. **Radford, A. et al. (2021)**, *"Learning Transferable Visual Models From Natural Language Supervision"*, ICML 2021 ([arXiv:2103.00020](https://arxiv.org/abs/2103.00020)): Đặt nền tảng cho mô hình **CLIP (`openai/clip-vit-base-patch32`)** học biểu diễn ảnh–văn bản trên 400 triệu cặp dữ liệu. Nhóm áp dụng kỹ thuật *prompt ensembling* (trung bình hóa và chuẩn hóa $L_2$ vector văn bản của 3 mẫu câu mô tả tương đương về hành động cưỡi ngựa ven biển) như khuyến nghị trong mục 3.1.4 của bài báo để giảm phương sai ngôn từ mà không cần huấn luyện lại trên dữ liệu hiếm.
  2. **Lin, T.-Y. et al. (2014)**, *"Microsoft COCO: Common Objects in Context"*, ECCV 2014 ([arXiv:1405.0312](https://arxiv.org/abs/1405.0312)): Mô tả quy chuẩn gán nhãn 80 lớp đối tượng (`instances`) và siêu dữ liệu giấy phép Creative Commons cho từng ảnh gốc trên Flickr, làm cơ sở thiết kế `baseline` công bằng và quản trị bản quyền từng mẫu trong [`data_manifest.csv`](data_manifest.csv).

### Dữ liệu và quyền sử dụng

- **Lý do chọn dữ liệu & cách chốt tập (`split_rule`):** Bộ MS COCO `val2017` (5.000 ảnh) phản ánh bối cảnh đời thực đa dạng, có sẵn tọa độ đối tượng chuẩn hóa để dựng `baseline` mạnh và đính kèm mã giấy phép riêng cho từng bức ảnh. Trước khi chạy bất kỳ truy vấn nào, nhóm kiểm tra điều kiện bản quyền trên 5.000 ảnh rồi lấy mẫu ngẫu nhiên cố định **1.500 ảnh với `seed = 42`** làm kho ứng viên `role = pool` (không dùng kho `pool` để tinh chỉnh tham số hay chọn lọc ngược câu truy vấn).
- **Quy mô mẫu, số cảnh & giới hạn:**
  - Tổng số mẫu trong [`data_manifest.csv`](data_manifest.csv): **1.500 mẫu** (`role = pool`), tất cả đều được kiểm tra tải thực tế và ghi nhận mã băm nguyên vẹn `SHA-256` (`transformations = none`).
  - Số nhóm cảnh (`group_id`): Toàn bộ **16 mẫu duy nhất** xuất hiện trong danh sách top-10 của hai phương pháp đã được mở xem trực tiếp kết hợp đối chiếu siêu dữ liệu thời gian chụp (`date_captured`) và xác nhận thuộc **16 cảnh độc lập hoàn toàn (`scene-01` đến `scene-16`)**. Với 1.484 mẫu nền còn lại trong kho `pool` (do COCO ẩn định danh tài khoản Flickr của người chụp), nhóm điền `unknown` đúng theo quy tắc *"Dùng `unknown` khi chưa xác định"*.
  - Giới hạn dữ liệu: (1) Tần suất tình huống cực hiếm (chỉ có 4 mẫu đúng trong 1.500 ảnh), khiến trần lý thuyết tối đa của **Precision@10** trên kho này là **4/10 (40,0%)**; (2) Nhãn `"horse"` của COCO gộp cả mô hình ngựa cơ khí trong cửa hàng (`000000213547.jpg`), và ảnh `000000260106.jpg` dù mang giấy phép mở `CC BY 2.0` vẫn có chữ đóng dấu (watermark) trên ảnh gốc.
- **Quyền sử dụng dữ liệu, nhãn và mô hình:**
  - **Nhãn đối tượng & chú thích COCO:** Thuộc **COCO Consortium**, phát hành theo giấy phép **Creative Commons Attribution 4.0 (CC BY 4.0)** ([Điều khoản sử dụng COCO](https://cocodataset.org/#termsofuse)).
  - **Ảnh gốc Flickr trong kho `pool`:** Toàn bộ 1.500 ảnh đều mang một trong 8 giấy phép Creative Commons / Flickr Commons / Public Domain hợp lệ được ghi rõ kèm URL trong cột `license_ref` của [`data_manifest.csv`](data_manifest.csv), cho phép nghiên cứu học thuật (`rights_status = allowed`, `approved_use = lab`, kiểm quyền ngày `2026-11-30` bởi `Nguyen Chi Tai (A-017)`).
  - **Chính sách chia sẻ tư liệu gốc (`share_allowed`):** Nhóm phân tách nghiêm ngặt theo điều khoản từng giấy phép:
    - Chỉ đặt `share_allowed = yes` với các ảnh thuộc giấy phép `CC BY 2.0`, `CC BY-SA 2.0`, `Flickr Commons` và `US Government Work (Public Domain)` (tổng cộng 401/1.500 ảnh). Nhóm chỉ trích xuất **4 ảnh nguyên bản thuộc giấy phép `CC BY 2.0`** trong tập top-10 đưa vào thư mục [`evidence/cc_by_samples/`](evidence/cc_by_samples/) để làm minh chứng trực quan trực tiếp (ghi công nguồn: các ảnh MS COCO `val2017` ID `214753`, `209829`, `260106`, `213547` từ Flickr theo giấy phép [CC BY 2.0](http://creativecommons.org/licenses/by/2.0/)).
    - Đặt `share_allowed = no` đối với các ảnh mang điều khoản `NonCommercial` hoặc `NoDerivs` (`CC BY-NC 2.0`, `CC BY-NC-SA 2.0`, `CC BY-NC-ND 2.0`, `CC BY-ND 2.0` — 1.099/1.500 ảnh) để tránh rủi ro phân phối lại trên kho mã nguồn công khai; thư mục ảnh tải tạm `data/` được loại trừ qua [`.gitignore`](.gitignore) và dẫn chiếu xác minh về báo cáo `README.md`.
  - **Mô hình sử dụng:** Trọng số `openai/clip-vit-base-patch32` phát hành theo giấy phép **MIT License**, cho phép sử dụng tự do trong học thuật và thương mại. Bài làm dùng dữ liệu thực tế từ MS COCO, không tự thu thập dữ liệu cá nhân và không dùng dữ liệu mô phỏng.

### Cài đặt và chạy lại

- **Môi trường & phiên bản thư viện** (khai báo tại [`requirements.txt`](requirements.txt)):
  - Hệ điều hành: macOS (Apple Silicon hỗ trợ tăng tốc `MPS`, tự động chuyển sang `CUDA` hoặc `CPU` trên máy khác)
  - `Python 3.9.6`, `torch==2.8.0`, `torchvision==0.23.0`, `transformers==4.57.6`, `Pillow==11.3.0`, `requests==2.32.5`, `numpy==1.26.4`
- **Các lệnh chạy lại từ đầu (từ thư mục `B/`):**
  ```bash
  # 1. Cài đặt thư viện cần thiết
  pip install -r requirements.txt

  # 2. Tải bộ annotation chính thức của MS COCO val2017 (nếu chưa có trong B/data/annotations/)
  mkdir -p data/annotations
  curl -L http://images.cocodataset.org/annotations/annotations_trainval2017.zip -o data/annotations_trainval2017.zip
  unzip -q -o data/annotations_trainval2017.zip annotations/instances_val2017.json annotations/captions_val2017.json -d data/
  rm data/annotations_trainval2017.zip

  # 3. Chốt kho 1.500 ảnh (seed=42), tải ảnh, tính SHA-256 và chạy Baseline + CLIP (K=10)
  USE_TF=0 USE_TORCH=1 python3 scripts/run_pipeline.py --k 10
  ```
- **Thứ tự ô trong Jupyter Notebook [`rare_scenario_retrieval.ipynb`](rare_scenario_retrieval.ipynb):** Chạy tuần tự từ **Ô 1 → Ô 5** (Ô 1: kiểm tra phiên bản & thiết bị MPS/CPU → Ô 2: in cấu hình [`submission.json`](submission.json) → Ô 3: thực thi pipeline truy vấn → Ô 4: xuất bảng điểm xếp hạng top-10 → Ô 5: kiểm định tính toàn vẹn bài nộp và tính `Precision@10`).
- **Bước chạy lại nhanh khi Demo (< 2 giây):**
  ```bash
  python3 scripts/verify_submission.py
  ```
  Lệnh này đối chiếu tự động lược đồ [`submission.json`](submission.json), tiêu đề cột và khóa ngoại giữa [`data_manifest.csv`](data_manifest.csv) với [`evidence/selected.csv`](evidence/selected.csv), kiểm tra tính nhất quán kết quả xác minh của các mẫu trùng lặp, kiểm tra điều kiện bản quyền tệp chia sẻ và in trực tiếp bảng kết quả `Precision@10`. Ngoài ra, chạy lại `USE_TF=0 USE_TORCH=1 python3 scripts/run_pipeline.py --k 10` khi đã có bộ nhớ đệm đặc trưng (`data/cache/clip_pool1500_embeddings.npz`) chỉ mất khoảng **3 giây**.

### Đối chứng và kết quả

- **Thiết lập hai phương pháp và điều kiện so sánh công bằng:**
  - **Cùng kho ứng viên & đơn vị đánh giá:** Cả hai phương pháp đều chạy tất định (`seed = null`) trên đúng **1.500 ảnh** của kho `coco-val2017-pool1500-seed42`, đơn vị đếm là **từng ảnh (`image`)**, cùng lấy `K = 10` kết quả đầu tiên và áp dụng chung quy tắc xác minh 3 điều kiện trong `protocol.verification_rule`.
  - **Đối chứng (`baseline`):** Lọc các ảnh trong kho có đồng thời nhãn đối tượng `person` và `horse` từ `instances_val2017.json` (có 21 ảnh đạt mức này), sau đó xếp hạng giảm dần theo điểm tương tác hình học giữa cặp bounding box người–ngựa: $S_{\text{geo}} = 0.50 \cdot \text{IoU} + 0.35 \cdot (1 - d_{\text{center}}) + 0.15 \cdot A_{\text{norm}}$.
  - **Phương pháp đề xuất (`proposed`):** Mã hóa toàn bộ 1.500 ảnh bằng bộ mã hóa thị giác **CLIP (`openai/clip-vit-base-patch32`)** và xếp hạng giảm dần theo độ tương đồng cosine với vector trung bình chuẩn hóa của 3 câu mô tả ngữ nghĩa cảnh cưỡi ngựa trên bãi biển.

- **Bảng tổng hợp kết quả định lượng (đơn vị đếm: `image`, minh chứng tại [`evidence/selected.csv`](evidence/selected.csv)):**

| Phương pháp | Precision@10 (tử số / mẫu số) | Precision@4 (tử số / mẫu số) | Recall@10 trên toàn kho (trên tổng 4 mẫu đúng có trong 1.500 ảnh) | Số nhóm cảnh trong Top-10 | Số nhóm cảnh đúng trong Top-10 |
| --- | --- | --- | --- | --- | --- |
| **`baseline`** (Lọc nhãn `person+horse` + hình học BBox) | **2 / 10 (20,0%)** | 2 / 4 (50,0%) | 2 / 4 (50,0%) | 10 cảnh | 2 cảnh (`scene-01`, `scene-04`) |
| **`proposed`** (CLIP `openai/clip-vit-base-patch32`) | **4 / 10 (40,0%)** | **4 / 4 (100,0%)** | **4 / 4 (100,0%)** | 10 cảnh | 4 cảnh (`scene-11`, `scene-04`, `scene-01`, `scene-12`) |

> **Nhận xét chính:** Phương pháp `proposed` tăng gấp đôi **Precision@10** từ **2/10 (20,0%)** lên **4/10 (40,0%)**, đồng thời đạt **tối đa trần lý thuyết trên kho dữ liệu này** khi xếp toàn bộ **4/4 ảnh đúng duy nhất** của kho 1.500 ảnh vào ngay 4 vị trí đầu tiên (**Precision@4 = 4/4 = 100,0%**).

- **Bảng kiểm chứng thủ công chi tiết Top-10 của hai phương pháp:**
  *(4 mẫu xuất hiện ở cả hai danh sách gồm `000000206838`, `000000434247`, `000000050380`, `000000574297` đều mang kết quả `verified` đồng nhất tuyệt đối).*

| Phương pháp | Hạng (`rank`) | `sample_id` | Nhóm cảnh (`group_id`) | Điểm xếp hạng | `verified` | Ghi chú xác minh thủ công & Đường dẫn bằng chứng |
| --- | --- | --- | --- | --- | --- | --- |
| `baseline` | 1 | `coco-val2017-000000206838` | `scene-01` | `0.5555` | `true` | Hai phụ nữ cưỡi hai con ngựa thật lội trong làn nước biển nông xanh ngọc ngay sát bãi cát trắng phía sau ([COCO URL](http://images.cocodataset.org/val2017/000000206838.jpg)). |
| `baseline` | 2 | `coco-val2017-000000439180` | `scene-02` | `0.5409` | `false` | **Sai bối cảnh:** Đoàn người cưỡi ngựa diễu hành trên đường cỏ/đất cạnh rừng thông và xe tải đỏ, không phải bãi biển ([COCO URL](http://images.cocodataset.org/val2017/000000439180.jpg)). |
| `baseline` | 3 | `coco-val2017-000000260106` | `scene-03` | `0.5313` | `false` | **Sai bối cảnh:** Vận động viên cưỡi ngựa nhảy qua rào chắn trên sân cỏ trường đua ([`evidence/cc_by_samples/000000260106.jpg`](evidence/cc_by_samples/000000260106.jpg)). |
| `baseline` | 4 | `coco-val2017-000000434247` | `scene-04` | `0.4919` | `true` | Nhóm 6 người cưỡi ngựa dọc bãi cát rộng ven biển với sóng vỗ và đàn chim hải âu ([COCO URL](http://images.cocodataset.org/val2017/000000434247.jpg)). |
| `baseline` | 5 | `coco-val2017-000000377486` | `scene-05` | `0.4872` | `false` | **Sai bối cảnh:** Người đội mũ rộng vành cưỡi ngựa trên sân cát bụi đấu bò rodeo có tường bê tông bao quanh ([COCO URL](http://images.cocodataset.org/val2017/000000377486.jpg)). |
| `baseline` | 6 | `coco-val2017-000000050380` | `scene-06` | `0.4799` | `false` | **Sai bối cảnh:** Người lớn dắt dây cho bé trai cưỡi ngựa lùn (pony) trên sân lát gạch trước ngôi nhà sơn đỏ ([COCO URL](http://images.cocodataset.org/val2017/000000050380.jpg)). |
| `baseline` | 7 | `coco-val2017-000000481582` | `scene-07` | `0.4634` | `false` | **Sai hành động & bối cảnh:** Ba người đứng trò chuyện và vuốt ve ngựa bên trong chuồng gỗ, không ai cưỡi ([COCO URL](http://images.cocodataset.org/val2017/000000481582.jpg)). |
| `baseline` | 8 | `coco-val2017-000000199236` | `scene-08` | `0.4606` | `false` | **Sai bối cảnh:** Người mặc giáp hiệp sĩ cầm thương cưỡi ngựa biểu diễn trên bãi cỏ xanh trước khán giả ([COCO URL](http://images.cocodataset.org/val2017/000000199236.jpg)). |
| `baseline` | 9 | `coco-val2017-000000574297` | `scene-09` | `0.4570` | `false` | **Sai bối cảnh:** Người đội mũ bảo hiểm cưỡi ngựa trên đường mòn đất cát ven đô thị, nền là rặng cây và nhà cao tầng ([COCO URL](http://images.cocodataset.org/val2017/000000574297.jpg)). |
| `baseline` | 10 | `coco-val2017-000000213547` | `scene-10` | `0.4352` | `false` | **Sai đối tượng & bối cảnh:** Phụ nữ cầm bánh sinh nhật ngồi trên ngựa đồ chơi chạy xu trong tiệm tạp hóa/cà phê ([`evidence/cc_by_samples/000000213547.jpg`](evidence/cc_by_samples/000000213547.jpg)). |
| `proposed` | 1 | `coco-val2017-000000214753` | `scene-11` | `0.3543` | `true` | Hai người cưỡi hai con ngựa thật đi dọc bãi cát xen sỏi đá sát mép sóng biển trắng xóa — `baseline` bỏ sót ngoài top-10 ([`evidence/cc_by_samples/000000214753.jpg`](evidence/cc_by_samples/000000214753.jpg)). |
| `proposed` | 2 | `coco-val2017-000000434247` | `scene-04` | `0.3366` | `true` | Nhóm 6 người cưỡi ngựa dọc bãi cát ven biển có sóng biển và hải âu ([COCO URL](http://images.cocodataset.org/val2017/000000434247.jpg)). |
| `proposed` | 3 | `coco-val2017-000000206838` | `scene-01` | `0.3322` | `true` | Hai phụ nữ cưỡi ngựa dưới vùng nước biển nông ngay trước dải cát trắng ven bờ ([COCO URL](http://images.cocodataset.org/val2017/000000206838.jpg)). |
| `proposed` | 4 | `coco-val2017-000000360661` | `scene-12` | `0.3118` | `true` | Ba nài ngựa (jockey) cưỡi ngựa phi nước đại trên bãi cát phẳng ven biển xanh — `baseline` bỏ sót ngoài top-10 ([COCO URL](http://images.cocodataset.org/val2017/000000360661.jpg)). |
| `proposed` | 5 | `coco-val2017-000000304812` | `scene-13` | `0.2919` | `false` | **Sai đối tượng (không có ngựa):** Bóng người cầm ván lướt sóng đi bộ trên bãi cát sát mép sóng biển lúc hoàng hôn ([COCO URL](http://images.cocodataset.org/val2017/000000304812.jpg)). |
| `proposed` | 6 | `coco-val2017-000000209829` | `scene-14` | `0.2903` | `false` | **Sai đối tượng (không có ngựa):** Người mặc đồ lặn đang *cưỡi* ván lướt sóng trên ngọn sóng biển gần kè đá ([`evidence/cc_by_samples/000000209829.jpg`](evidence/cc_by_samples/000000209829.jpg)). |
| `proposed` | 7 | `coco-val2017-000000574297` | `scene-09` | `0.2761` | `false` | **Sai bối cảnh (không có biển):** Người cưỡi ngựa trên đường mòn đất cát sáng màu ven công viên đô thị ([COCO URL](http://images.cocodataset.org/val2017/000000574297.jpg)). |
| `proposed` | 8 | `coco-val2017-000000224664` | `scene-15` | `0.2748` | `false` | **Sai đối tượng (không có ngựa):** Nhóm người thả diều trên bãi biển cát rộng có sóng vỗ ([COCO URL](http://images.cocodataset.org/val2017/000000224664.jpg)). |
| `proposed` | 9 | `coco-val2017-000000050380` | `scene-06` | `0.2740` | `false` | **Sai bối cảnh:** Bé trai cưỡi ngựa lùn trên sân gạch trước nhà ([COCO URL](http://images.cocodataset.org/val2017/000000050380.jpg)). |
| `proposed` | 10 | `coco-val2017-000000272148` | `scene-16` | `0.2716` | `false` | **Sai đối tượng (không có ngựa):** Nhóm người nằm chèo ván lướt sóng ngoài vùng nước biển gần bãi cát ([COCO URL](http://images.cocodataset.org/val2017/000000272148.jpg)). |

### Phân tích lỗi và bước tiếp theo

- **Phân tích ca sai điển hình của phương pháp đề xuất (`proposed` - CLIP):**
  - **Ca lỗi trực quan:** Mẫu `coco-val2017-000000209829` (Hạng 6, điểm cosine `0.2903`, xem tệp [`evidence/cc_by_samples/000000209829.jpg`](evidence/cc_by_samples/000000209829.jpg)) chụp một người đàn ông đang đứng cưỡi ván lướt sóng trên ngọn sóng biển trắng xóa, hoàn toàn không có con ngựa nào; tương tự là mẫu `coco-val2017-000000304812` ở Hạng 5 (`0.2919`, người ôm ván lướt sóng trên cát lúc hoàng hôn). Ngược lại, ở Hạng 7 (`coco-val2017-000000574297`, `0.2761`), ảnh có người cưỡi ngựa thật trên nền đất cát vàng nhạt khá giống cát biển nhưng hậu cảnh là tòa nhà thành phố.
  - **Nguyên nhân kỹ thuật:**
    1. *Chạm trần số lượng mẫu hiếm trong kho:* Cả kho 1.500 ảnh chỉ tồn tại đúng 4 mẫu dương tính thật và CLIP đã gom trọn cả 4 mẫu này vào Hạng 1–4 (`0.3118` → `0.3543`). Từ Hạng 5 trở đi xuất hiện bước sụt điểm rõ rệt xuống dưới `0.292`.
    2. *Giới hạn "Bag-of-Concepts" của vector nhúng đơn (Global Embedding Bottleneck):* Khi không còn ảnh nào thỏa mãn đồng thời cả hai vế *(cưỡi ngựa)* VÀ *(bãi biển/sóng nước)*, tích vô hướng toàn cục của CLIP vẫn cho điểm khá cao (~`0.27–0.29`) cho những ảnh khớp mạnh với một nửa câu truy vấn — đặc biệt cụm từ *"riding ... ocean waves / sandy beach"* cộng hưởng ngữ nghĩa rất mạnh với hành động *riding a surfboard on ocean waves*.
- **Phân tích ca sai thú vị của đối chứng (`baseline`):** Mẫu `coco-val2017-000000213547` (Hạng 10, [`evidence/cc_by_samples/000000213547.jpg`](evidence/cc_by_samples/000000213547.jpg)) là cảnh phụ nữ ngồi trên thú nhún hình con ngựa chạy xu trong cửa hàng bánh, nhưng vẫn lọt top do nhãn `"horse"` trong COCO không tách biệt động vật sống với mô hình đồ chơi, còn mẫu `000000481582` (Hạng 7) có người đứng sát chuồng ngựa làm BBox đè lên nhau dù không hề cưỡi.
- **Hướng xử lý & bước kiểm chứng tiếp theo:**
  1. **Kiến trúc truy vấn lai hai tầng (Object-Gated Multimodal Retrieval):** Kết hợp bộ phát hiện đối tượng từ vựng mở (như YOLO-World hoặc Grounding DINO với điều kiện bắt buộc tồn tại thực thể `real horse` + `person` ở ngưỡng recall cao) trước khi xếp hạng bằng CLIP. Riêng bước lọc thực thể này sẽ loại bỏ ngay 4/6 ca dương tính giả mang chủ đề lướt sóng/thả diều trên biển (Hạng 5, 6, 8, 10 của CLIP).
  2. **Ngưỡng cắt thích ứng & Hậu kiểm bằng VLM (Cross-Encoder Verification):** Áp dụng ngưỡng điểm tương đồng $\tau = 0.30$ (quan sát được khoảng cách tách lớp tự nhiên giữa Hạng 4 `0.3118` và Hạng 5 `0.2919`), kết hợp đưa top ứng viên qua một Vision-Language Model suy luận chi tiết (ví dụ Qwen2.5-VL) để kiểm tra độc lập từng mệnh đề trong `verification_rule` trên tập mở rộng 5.000 ảnh đầy đủ của `val2017`.

### Demo và đóng góp

- **Phân công đóng góp các thành viên nhóm `A-017` (Đội AI Phượng Hoàng):**

| Thành viên | Tài khoản GitHub | Nội dung đóng góp trong bài Lab Day 16 (Đề B) |
| --- | --- | --- |
| **Nguyễn Chí Tài** *(Nhóm trưởng)* | `@nguyen-chi-tai-2005` | Thiết kế giao thức thử nghiệm (`submission.json`), kiểm tra giấy phép Creative Commons cho 1.500 mẫu trong `data_manifest.csv` và tổng hợp báo cáo. |
| **Đặng Anh Tuyền** | `@tuyenda2011` | Xây dựng phương pháp đối chứng `baseline` lọc siêu dữ liệu `instances_val2017` và hàm tính điểm tương tác hình học bounding box người–ngựa. |
| **Phạm Thị Lương** | `@luw369` | Triển khai pipeline truy vấn ngữ nghĩa đa phương thức `proposed` với mô hình `openai/clip-vit-base-patch32` (prompt ensembling & bộ nhớ đệm nhúng). |
| **Nguyễn Cao Ngọc Đức** | `@ducnguyen-ai` | Kiểm chứng thủ công độc lập 16 ảnh duy nhất trong top-10 của hai phương pháp, gán mã nhóm cảnh `scene-01`..`scene-16` và hoàn thiện `evidence/selected.csv`. |
| **Phạm Anh Tuấn** | `@AnhTuan2003ml` | Đóng gói Jupyter Notebook tái lập [`rare_scenario_retrieval.ipynb`](rare_scenario_retrieval.ipynb), viết kịch bản kiểm định tự động [`scripts/verify_submission.py`](scripts/verify_submission.py) và phân tích lỗi. |

- **Các bước thực hiện khi Demo trực tiếp:**
  1. Mở [`submission.json`](submission.json) trình bày định nghĩa tình huống hiếm (`scenario`), quy tắc chốt kho 1.500 ảnh (`seed=42`) và 3 điều kiện xác minh (`verification_rule`).
  2. Chạy trực tiếp lệnh `USE_TF=0 USE_TORCH=1 python3 scripts/run_pipeline.py --k 10` (hoặc chạy Ô 3–Ô 5 trong [`rare_scenario_retrieval.ipynb`](rare_scenario_retrieval.ipynb)) để tái tạo kết quả xếp hạng của cả `baseline` và `proposed` trong ~3 giây, tiếp theo chạy `python3 scripts/verify_submission.py` để xác nhận **Precision@10** tăng từ **2/10 (20,0%)** lên **4/10 (40,0%)** (và **Precision@4 = 4/4 = 100,0%**).
  3. Đối chiếu trực quan ngay trên các tệp ảnh được phép chia sẻ (`CC BY 2.0`) trong [`evidence/cc_by_samples/`](evidence/cc_by_samples/): so sánh ca đúng Hạng 1 của CLIP (`000000214753.jpg` — hai người cưỡi ngựa sát sóng biển mà `baseline` bỏ sót) với ca sai Hạng 6 của CLIP (`000000209829.jpg` — người cưỡi ván lướt sóng) và ca sai Hạng 10 của `baseline` (`000000213547.jpg` — cưỡi ngựa đồ chơi trong tiệm bánh).
- **Lời giải thích nhanh một ca sai khi vấn đáp Demo:** Ở Hạng 6 của `proposed` (`000000209829.jpg`), mô hình CLIP chấm điểm tương đồng cao (`0.2903`) cho ảnh một vận động viên đang *cưỡi ván lướt sóng trên sóng biển* vì toàn bộ 4 ảnh cưỡi ngựa trên biển thật trong kho 1.500 ảnh đã được đẩy hết lên Hạng 1–4; lúc này vector nhúng toàn cục của CLIP bị thu hút bởi sự trùng khớp mạnh của bối cảnh *sóng biển* kết hợp với động từ *riding* (cưỡi ván thay vì cưỡi ngựa). Lỗi này khắc phục triệt để bằng cách thêm tầng lọc phát hiện thực thể `horse` trước khi tính điểm ngữ nghĩa CLIP.
