# Các lệnh chạy bài tập From Language to Logic

Tài liệu dành cho **PowerShell trên Windows**, sử dụng môi trường Python trong thư mục `logic/.venv`. Chạy khối chuẩn bị trước, sau đó chọn phần cần kiểm tra. Không cần kích hoạt môi trường ảo.

Nguồn đề bài: [Stanford CS221, Spring 2025 - From Language to Logic](https://stanford-cs221.github.io/spring2025/assignments/logic/index.html).

## 1. Chuẩn bị terminal

```powershell
Set-Location -LiteralPath "D:\CTU\NĂM 4_HK1\CT223H Nền tảng trí tuệ nhân tạo\Stanford\Project 2\logic"
$LogicPython = (Resolve-Path -LiteralPath ".\.venv\Scripts\python.exe").Path
& $LogicPython --version
```

Môi trường hiện tại dùng Python 3.12.15. Biến `$LogicPython` chỉ có hiệu lực trong terminal đang mở; khi mở terminal mới, chạy lại khối trên. Các lệnh bên dưới dùng `-X utf8` để xử lý văn bản và đường dẫn tiếng Việt.

## 2. Kiểm thử toàn bộ và lưu kết quả

Chạy tất cả kiểm thử lập trình có sẵn, gồm các câu extra credit của Problem 5:

```powershell
& $LogicPython -X utf8 grader.py
```

Chạy các kiểm thử thuộc nhóm basic (trong phiên bản này, các kiểm thử lập trình đều thuộc nhóm này):

```powershell
& $LogicPython -X utf8 grader.py basic
```

Hiển thị thêm các mục chấm thủ công của Problem 6 và Problem 7:

```powershell
& $LogicPython -X utf8 grader.py all
```

Chạy kiểm thử và đồng thời lưu kết quả vào thư mục `Báo cáo`:

```powershell
& $LogicPython -X utf8 grader.py | Tee-Object -FilePath "..\Báo cáo\ket-qua-kiem-thu.txt"
```

Lệnh lưu kết quả sẽ ghi đè file cùng tên. Mốc đối chiếu trong log đã lưu của bản code hiện tại là **30/30 points + 6.0/6.0 extra credit**. Đây là điểm kiểm thử lập trình; các câu viết báo cáo được chấm riêng. Thông báo chung về hidden test ở cuối grader không có nghĩa phiên bản này có thêm hidden test đã được chấm.

## 3. Problem 1: Propositional logic

Mỗi dòng là một lệnh độc lập; chạy dòng tương ứng sau khi sửa hàm trong `submission.py`.

| Câu | Hàm | Nội dung |
| --- | --- | --- |
| 1a | `formula1a()` | Mùa hè, California và mưa |
| 1b | `formula1b()` | Ướt khi và chỉ khi mưa hoặc bật vòi tưới |
| 1c | `formula1c()` | Ngày hoặc đêm, nhưng không đồng thời |

```powershell
& $LogicPython -X utf8 grader.py 1a
& $LogicPython -X utf8 grader.py 1b
& $LogicPython -X utf8 grader.py 1c
```

## 4. Problem 2: First-order logic

Kiểm tra các hàm `formula2a()`, `formula2b()`, `formula2c()`, `formula2d()`:

```powershell
& $LogicPython -X utf8 grader.py 2a
& $LogicPython -X utf8 grader.py 2b
& $LogicPython -X utf8 grader.py 2c
& $LogicPython -X utf8 grader.py 2d
```

## 5. Problem 3: Liar puzzle

Các công thức và truy vấn nằm trong hàm `liar()`.

Kiểm tra riêng sáu công thức (chỉ số bắt đầu từ 0):

```powershell
& $LogicPython -X utf8 grader.py 3a-0
& $LogicPython -X utf8 grader.py 3a-1
& $LogicPython -X utf8 grader.py 3a-2
& $LogicPython -X utf8 grader.py 3a-3
& $LogicPython -X utf8 grader.py 3a-4
& $LogicPython -X utf8 grader.py 3a-5
```

Kiểm tra các công thức kết hợp và chạy truy vấn ai làm sập máy chủ:

```powershell
& $LogicPython -X utf8 grader.py 3a-all
& $LogicPython -X utf8 grader.py 3a-run
```

Kết quả đối chiếu của `3a-run`: `Yes: ['mark']`, `Maybe: []`; những người còn lại nằm trong nhóm `No`. Các mô hình ví dụ được in ra để minh họa suy luận, không phải lỗi.

`CrashedServer('$x')` là biểu thức Python dùng bên trong hàm `liar()`. **Không nhập biểu thức này vào PowerShell**; muốn thực hiện truy vấn, chạy lệnh `3a-run` phía trên.

## 6. Problem 4: Odd and even integers

Các công thức và truy vấn nằm trong hàm `ints()`.

```powershell
& $LogicPython -X utf8 grader.py 4a-0
& $LogicPython -X utf8 grader.py 4a-1
& $LogicPython -X utf8 grader.py 4a-2
& $LogicPython -X utf8 grader.py 4a-3
& $LogicPython -X utf8 grader.py 4a-4
& $LogicPython -X utf8 grader.py 4a-5
& $LogicPython -X utf8 grader.py 4a-all
& $LogicPython -X utf8 grader.py 4a-run
```

`4a-all` kiểm tra tổ hợp công thức; `4a-run` thực hiện truy vấn của bài bằng bộ suy luận trong grader.

## 7. Problem 5: Semantic parsing (extra credit)

### 5a: createRule1()

```powershell
& $LogicPython -X utf8 grader.py 5a-1
& $LogicPython -X utf8 grader.py 5a-2
& $LogicPython -X utf8 grader.py 5a-3
& $LogicPython -X utf8 grader.py 5a-4
& $LogicPython -X utf8 grader.py 5a-5
```

### 5b: createRule2()

```powershell
& $LogicPython -X utf8 grader.py 5b-1
& $LogicPython -X utf8 grader.py 5b-2
& $LogicPython -X utf8 grader.py 5b-3
```

### 5c: createRule3()

```powershell
& $LogicPython -X utf8 grader.py 5c-1
& $LogicPython -X utf8 grader.py 5c-2
& $LogicPython -X utf8 grader.py 5c-3
& $LogicPython -X utf8 grader.py 5c-4
```

**Lưu ý về tên kiểm thử:** grader chọn đúng tên đầy đủ, không chọn theo tiền tố. Ví dụ, dùng `3a-run`, không dùng `3a`; dùng `5a-1`, không dùng `5a`. Muốn chạy tất cả, bỏ đối số tên kiểm thử.

## 8. Thử giao diện ngôn ngữ tự nhiên nli.py

Nhập lệnh này tại dấu nhắc PowerShell `PS ...>`:

```powershell
& $LogicPython -X utf8 nli.py
```

Khi xuất hiện lời chào `Hello! Talk to me in English.` và dấu nhắc `>`, chương trình đang chờ câu tiếng Anh. Nhập từng dòng sau, nhấn Enter sau mỗi dòng:

```text
Every person likes some cat.
Every cat is a mammal.
Every person likes some mammal?
```

Hai câu đầu thêm thông tin vào cơ sở tri thức; câu cuối hỏi kết luận và cho kết quả `Yes.` khi các quy tắc đã được cài đặt đúng.

Thử tiếp quy tắc 5b, dùng `forget` để bắt đầu với cơ sở tri thức mới:

```text
forget
There is some cat that every person likes.
Every cat is a mammal.
There is some mammal that every person likes?
```

Thử quy tắc 5c:

```text
forget
Jon is a person.
Garfield is a cat.
Jon likes Garfield.
If a person likes a cat then the former feeds the latter.
Jon feeds Garfield?
```

Hai câu hỏi cuối của các ví dụ trên cũng cho kết quả `Yes.`.

Các lệnh nhập **bên trong nli.py**, tại dấu nhắc `>`:

| Lệnh | Tác dụng |
| --- | --- |
| `help` | Xem các lệnh hỗ trợ |
| `dump` | Hiển thị cơ sở tri thức |
| `forget` | Xóa thông tin đang giữ để thử một ví dụ mới |
| `verbose 1` | Hiển thị thêm quá trình phân tích và công thức logic |
| `verbose 0` | Trở lại mức hiển thị mặc định |

Câu cung cấp thông tin kết thúc bằng dấu `.`; câu hỏi kết thúc bằng dấu `?`. Bộ ngữ pháp chỉ hỗ trợ các mẫu câu và từ vựng của bài, không hiểu mọi câu tiếng Anh. Có thể dùng các danh từ `cat`, `tabby`, `mammal`, `person`, động từ `likes`, `feeds` và tên `Garfield`, `Pluto`, `Jon` trong các ví dụ.

Để thoát trên Windows, nhấn **Ctrl+Z rồi Enter**. Có thể dùng **Ctrl+C** để ngắt chương trình; nếu thấy `KeyboardInterrupt` sau khi ngắt thì đó là kết quả của thao tác này.

## 9. Problem 6 và Problem 7: Phần viết báo cáo

| Câu | Nội dung chính | Điểm |
| --- | --- | ---: |
| 6a | Hệ thống logic cung cấp điều gì để giải thích kết luận? | 2 |
| 6b | Vì sao chuỗi suy luận có thể chưa đủ để giải thích? | 2 |
| 6c | Các lợi ích của khả năng giải thích trong tình huống bài toán | 2 |
| 7a | Soundness và completeness khi dùng LLM | 4 |
| 7b | So sánh hai hệ thống theo yêu cầu của tình huống thứ nhất | 2 |
| 7c | So sánh hai hệ thống theo yêu cầu của tình huống thứ hai | 2 |

Tổng phần viết là **14 điểm**, được chấm thủ công dựa trên báo cáo. `grader.py all` chỉ liệt kê các mục này, không tự chấm nội dung câu trả lời. Báo cáo và kết quả kiểm thử lưu trong thư mục `Project 2/Báo cáo`.

Các file báo cáo đã lưu theo cách tổ chức của Project 1:

- `Báo cáo/logic-report.pdf`: bản PDF để xem hoặc nộp.
- `Báo cáo/overleaf-fixed/logic-template.tex`: mã nguồn LaTeX đã điền câu trả lời và nguồn đề bài.
- `Báo cáo/logic-report-source.zip`: bản mã nguồn tải từ Overleaf để sao lưu hoặc nhập lại vào Overleaf.
- `Báo cáo/ket-qua-kiem-thu.txt`: kết quả chạy grader.

Sau khi sửa trên Overleaf, biên dịch lại rồi tải bản PDF và mã nguồn mới để cập nhật các file lưu cục bộ này.

## 10. Các lỗi thường gặp

### Không tìm thấy .venv hoặc grader.py

Kiểm tra vị trí terminal:

```powershell
Get-Location
Test-Path -LiteralPath ".\.venv\Scripts\python.exe"
Test-Path -LiteralPath ".\grader.py"
```

Hai lệnh `Test-Path` phải trả về `True`. Nếu đang ở `Project 2` thay vì `Project 2\logic`, chạy lại khối chuẩn bị ở mục 1. `.venv` của bài này nằm trong `logic`, nên đường dẫn tương đối phụ thuộc thư mục đang đứng.

### Biến $LogicPython chưa có giá trị

Chạy lại mục 1 trong terminal hiện tại. Hoặc, sau khi vào đúng thư mục `logic`, dùng trực tiếp:

```powershell
& ".\.venv\Scripts\python.exe" -X utf8 grader.py
```

### PowerShell báo một tên hàm logic không được nhận diện

Các tên như `Atom`, `Forall`, `CrashedServer` là tên trong mã Python, không phải lệnh PowerShell. Sửa công thức trong `submission.py`, rồi chạy grader tương ứng.

### Editor gạch đỏ Formula, Atom, And... nhưng grader chạy được

Chọn Python interpreter là `Project 2\logic\.venv\Scripts\python.exe`, kiểm tra cấu hình phân tích mã và tải lại cửa sổ editor nếu cần. Đối chiếu thông báo trong bảng Problems với kết quả chạy grader để xác định lỗi thực thi hay lỗi phân tích tĩnh.

## 11. Chuỗi lệnh ngắn để trình bày kết quả

Chạy mục 1 trước, rồi dùng:

```powershell
& $LogicPython -X utf8 grader.py 1c
& $LogicPython -X utf8 grader.py 2d
& $LogicPython -X utf8 grader.py 3a-run
& $LogicPython -X utf8 grader.py 4a-run
& $LogicPython -X utf8 nli.py
```

Trong `nli.py`, nhập ví dụ ở mục 8 rồi thoát. Cuối cùng chạy kiểm thử toàn bộ và lưu log bằng lệnh ở mục 2.
