# BÍ KÍP THI PROLOG CỨU SINH — CT223H (DÀNH CHO DÂN C/JAVA)

> Tài liệu thiết kế để **tra cứu trong 10 giây** trong phòng thi (chuẩn **GNU Prolog**).
> Mọi bài lạ thầy cho trên lớp đều chỉ là biến tấu từ **8 Khuôn Vàng** ở Phần 5 — chỉ cần chép đúng khuôn và sửa dòng có đánh dấu `% <<< ĐỔI Ở ĐÂY >>>`.

---

## MỤC LỤC TRA NHANH TRONG PHÒNG THI

1. **[PHẦN 1: 10 Bẫy Chết Người Của Dân C/Java & Cấp Cứu Lỗi GNU Prolog](#phần-1-10-bẫy-chết-người-của-dân-cjava--cấp-cứu-lỗi)**
2. **[PHẦN 2: Từ Điển Đọc Đề Thi Tiếng Anh → Chọn Đúng Khuôn](#phần-2-từ-điển-đọc-đề-thi-tiếng-anh--chọn-đúng-khuôn)**
3. **[PHẦN 3: Biểu Diễn Tri Thức, Logic & Quan Hệ Gia Đình](#phần-3-biểu-diễn-tri-thức-logic--quan-hệ-gia-đình)**
4. **[PHẦN 4: Đệ Quy Số Học (Giai thừa, Lũy thừa, Nguyên tố, UCLN, Tổng chữ số...)](#phần-4-đệ-quy-số-học)**
5. **[PHẦN 5: 8 KHUÔN VẠN NĂNG XỬ LÝ DANH SÁCH (Gặp đề lạ cứ mở phần này!)](#phần-5-8-khuôn-vạn-năng-xử-lý-danh-sách)**
   - **Khuôn 1:** Đếm / Tính tổng / Tính tích / Trung bình cộng (có hoặc không có điều kiện)
   - **Khuôn 2:** Lọc mảng `Filter` (giữ phần tử thỏa điều kiện: `< N`, chẵn, lẻ, nguyên tố, xóa hết `X`...)
   - **Khuôn 3:** Biến đổi từng phần tử `Map` (nhân đôi, bình phương, đổi số âm thành `0`...)
   - **Khuôn 4:** Tìm kiếm, Lấy vị trí `I`, Tìm vị trí của `X`, Đếm số lần xuất hiện, `Max`, `Min`, Kiểm tra tăng dần
   - **Khuôn 5:** Vị trí lẻ vs Vị trí chẵn & Tách 1 mảng thành 2 mảng (Chẵn / Lẻ, Âm / Dương)
   - **Khuôn 6:** Thêm đầu, Thêm cuối, Chèn vị trí `I`, Xóa vị trí `I`, Xóa đầu tiên, Thay vị trí `I`, Hoán vị `I & J`
   - **Khuôn 7:** Nối mảng, Đảo ngược mảng (`reverse`), Kiểm tra đối xứng (`palindrome`), Lấy/Bỏ `K` phần tử đầu
   - **Khuôn 8:** Xóa trùng lặp & Tập hợp 2 danh sách (Giao, Hợp, Hiệu, Tập con)

---

## PHẦN 1: 10 BẪY CHẾT NGƯỜI CỦA DÂN C/JAVA & CẤP CỨU LỖI

### 1. CẤM khai báo nguyên mẫu hàm kiểu `cha(C, X).` hay `nam(X).`!
- Trong C bạn quen khai báo `void cha(C, X);` ở đầu file.
- Trong Prolog, viết `cha(C, X).` có nghĩa là **"MỌI THỨ TRÊN ĐỜI ĐỀU LÀ CHA CỦA MỌI THỨ"** → toàn bộ chương trình chạy sai sạch hoặc báo lỗi `instantiation_error`!
- **Quy tắc:** Chỉ viết sự kiện với **hằng cụ thể** (ví dụ `cha(minh, an).`), tuyệt đối không viết sự kiện trống toàn biến!

### 2. Chữ HOA vs Chữ thường (Sai 1 chữ cái là toang!)
- **BIẾN (Variables):** Bắt buộc bắt đầu bằng **CHỮ IN HOA** hoặc `_` (`X`, `Y`, `L1`, `KQ`, `H`, `T`, `_`).
- **HẰNG & TÊN VỊ TỪ (Atoms / Predicates):** Bắt buộc bắt đầu bằng **chữ thường** (`john`, `socrates`, `cha`, `tong_le`), hoặc bọc trong nháy đơn `'John'`.
- **Trùng tên biến trong cùng 1 mệnh đề = BẮT BUỘC BẰNG NHAU.** Biến chỉ dùng 1 lần và không quan tâm giá trị thì thay bằng `_` (mỗi dấu `_` là một biến độc lập hoàn toàn).

### 3. Mệnh đề nào biết biến của mệnh đề đó (ngăn cách bởi dấu chấm `.`)
- Hai dòng cách nhau bởi dấu chấm `.` là **2 hàm riêng biệt, KHÔNG xài chung biến**!
- Khi nhánh `IF` ở mệnh đề trên bị sai, Prolog **xóa sạch trí nhớ** của mệnh đề trên và đưa **nguyên mảng gốc ban đầu** xuống mệnh đề `ELSE` ở dưới.
- Vì vậy ở mệnh đề `ELSE`, muốn vứt phần tử đầu đi để lấy đuôi thì **bắt buộc viết `[_ | T]`** (cây dao chặt đầu), **CẤM viết mỗi chữ `T`** (viết `T` là nó nuốt lại nguyên mảng gốc → lặp vô tận treo máy!).

### 4. Phân biệt các cách viết Mảng (List) — Chỗ hay lú nhất!
| Cú pháp | Ý nghĩa | Ghi chú sống còn |
| :--- | :--- | :--- |
| `[]` | Mảng **rỗng** (0 phần tử) | Điều kiện dừng cơ bản nhất |
| `[X]` hoặc `[_]` | Mảng có **đúng 1 phần tử** | `[40]` thực chất là `[40 \| []]` |
| `[H \| T]` | Đầu là `H` (1 phần tử), đuôi là `T` (**1 mảng**) | Mảng 1 phần tử `[40]` vẫn tách được `H = 40, T = []`! |
| `[H1, H2 \| T]` | Tách **2 phần tử đầu** cùng lúc, đuôi là `T` | Chỉ khớp được mảng có **từ 2 phần tử trở lên** |
| `T` vs `[T]` | `T` **đã là mảng rồi**! | Khi gọi đệ quy truyền đuôi: viết trần trụi **`T`**, **CẤM bọc `[T]`**! |
| `L1[H\|T]` | **SAI CÚ PHÁP!** (quen tay C/Java) | Bỏ `L1`, chỉ viết thẳng **`[H\|T]`** |

### 5. Quy tắc vàng đặt `is` (Không bao giờ bị `instantiation_error` nữa!)
Trong `KetQua is BieuThuc`: **Mọi biến bên PHẢI chữ `is` bắt buộc phải ĐÃ CÓ SỐ rồi!**
```prolog
vitu(N, KQ) :-
    N > 0,
    N1 is N - 1,          % (1) Tính ĐẦU VÀO mới từ biến đã biết (N) --> ĐẶT TRƯỚC ĐỆ QUY!
    vitu(N1, KQ1),        % (2) Gọi đệ quy --> chạy xong mới có KQ1!
    KQ is KQ1 + N.        % (3) Tính ĐẦU RA từ biến đệ quy trả về (KQ1) --> ĐẶT SAU ĐỆ QUY!
                          %     (CẤM viết ngược thành: KQ1 is KQ + N)
```

### 6. Bảng toán tử Số học & So sánh (Đi thi cực dễ viết nhầm C/Java!)
| Ý nghĩa | Prolog | CẤM viết kiểu C/Java |
| :--- | :--- | :--- |
| Nhỏ hơn / Lớn hơn | `<` , `>` | |
| Lớn hơn hoặc bằng | **`>=`** | |
| **Nhỏ hơn hoặc bằng** | **`=<`** | CẤM viết `<=` (báo lỗi cú pháp ngay!) |
| **Bằng nhau (giá trị số)** | **`=:=`** | `1 + 2 =:= 3` (đúng), còn `1 + 2 = 3` (sai!) |
| **Khác nhau (giá trị số)** | **`=\=`** | CẤM viết `!=` |
| **Khác nhau (tên / ký hiệu)** | **`X \= Y`** | Phải đặt **CUỐI CÙNG** sau khi `X, Y` đã có giá trị! |
| Chia nguyên / Chia lấy dư | **`//`** , **`mod`** | Số lẻ: `abs(H) mod 2 =:= 1` ; Số chẵn: `abs(H) mod 2 =:= 0` |
| Phép VÀ / Phép HOẶC / Phủ định | **`,`** / **`;`** / **`\+`** | Phủ định `\+ goal(X)` cũng đặt sau khi `X` đã có giá trị |

### 7. Mảng bất biến — Làm nhiều bước phải nối qua biến tạm `L1`, `L2`
Muốn sửa mảng `L` hai lần liên tiếp:
- **SAI:** `thay(L, ..., KQ), thay(L, ..., KQ).` → báo `no` ngay!
- **ĐÚNG:** `thay(L, ..., L1), thay(L1, ..., KQ).` (`L` → ra mảng tạm `L1` → sửa tiếp trên `L1` ra `KQ`).

### 8. Các mệnh đề cùng tên và cùng số tham số phải đặt LIỀN NHAU
- Không được viết `cha(a, b).` rồi xen `me(c, d).` ở giữa rồi lại viết `cha(e, f).` ở dưới. Gom hết `cha` một chỗ, `me` một chỗ!

### 9. Hiểu bản chất `[H | T1]` trên dòng đầu (khỏi bị lú trong phòng thi)
Hai cách viết sau **giống hệt nhau 100%** (nếu viết gộp bị rối thì cứ viết tường minh 2 bước như Cách 2!):
```prolog
% Cách 1 (Viết gộp chuẩn sách):        % Cách 2 (Viết tường minh như C/Java):
nhohon([H|T], N, [H|T1]) :-            nhohon([H|T], N, KQ) :-
    H < N, !,                              H < N, !,
    nhohon(T, N, T1).                      nhohon(T, N, T1),
                                           KQ = [H|T1].
```

### 10. Cấp cứu nhanh trên phần mềm GNU Prolog trong phòng thi
- **Lưu file ở thư mục KHÔNG DẤU TIẾNG VIỆT** (ví dụ `D:/thi_prolog/bai1.pl`).
- Nạp file: để dấu nhắc `| ?-` **trống trơn** rồi bấm **`File → Consult...`** (hoặc gõ `consult('D:/thi_prolog/bai1.pl').`). Mỗi lần sửa code và `Ctrl+S` **nhớ Consult lại**!
- Lỡ gõ dở không có dấu chấm `.` bị kẹt dòng trắng: gõ `.` rồi Enter cho nó báo lỗi 1 cái để lấy lại dấu nhắc `| ?-`.
- Hiện kết quả kèm dấu `?` chờ: bấm **Enter** để dừng (`yes`), bấm **`;`** để tìm nghiệm tiếp theo.
- Bảng đọc lỗi nhanh:
  - `instantiation_error, (is)/2` hoặc `(>)/2`: Có biến bên phải `is` hoặc trong `<, >` **chưa có giá trị** (kiểm tra xem có viết ngược `S1 is S + H` hoặc đặt `I1 is I - 1` sau đệ quy không!).
  - `syntax_error ... . or operator expected`: Quên dấu chấm `.` cuối mệnh đề, hoặc viết `<=` thay vì `=<`, hoặc viết `L[H|T]`.
  - Đứng đơ / `stack overflow`: Quên `I > 1` / `N > 0`, hoặc truyền lại `[H|T]` thay vì `T` vào đệ quy.

---

## PHẦN 2: TỪ ĐIỂN ĐỌC ĐỀ THI TIẾNG ANH → CHỌN ĐÚNG KHUÔN

> **CẢNH BÁO DỄ ĐỌC NHẦM NHẤT:**
> - **`odd / even elements` (hoặc `numbers`, `values`)** = phần tử có **GIÁ TRỊ** lẻ / chẵn (`abs(H) mod 2 =:= 1` hoặc `0`) → dùng **Khuôn 1 hoặc Khuôn 2**.
> - **`elements at odd / even positions` (hoặc `indices`, `1-based`)** = phần tử nằm ở **VỊ TRÍ** lẻ / chẵn → dùng **Khuôn 5** (`[H1, _|T]`).

| Cụm từ trong đề Tiếng Anh | Nghĩa Tiếng Việt | Cú pháp / Khuôn cần dùng |
| :--- | :--- | :--- |
| `Define a predicate p(X, Y)` | Định nghĩa vị từ `p(X, Y)` | Đặt đúng tên hàm và số tham số đề cho! |
| `empty list` | Danh sách rỗng | `[]` |
| `head` / `tail` | Phần tử đầu / Phần đuôi | `[H \| T]` |
| `length` / `number of elements` | Độ dài / Đếm số phần tử | Khuôn 1.1 |
| `sum` / `product` / `average (mean)` | Tổng / Tích / Trung bình cộng | Khuôn 1.1, 1.3 |
| `odd` / `even` | Lẻ / Chẵn | `abs(H) mod 2 =:= 1` / `abs(H) mod 2 =:= 0` |
| `positive` / `negative` / `non-negative` | Dương (`> 0`) / Âm (`< 0`) / Không âm (`>= 0`) | Khuôn 1.2 hoặc Khuôn 2 |
| `divisible by K` / `multiple of K` | Chia hết cho `K` / Bội của `K` | `H mod K =:= 0` |
| `strictly less than N` / `greater than N` | Nhỏ hơn hẳn `< N` / Lớn hơn hẳn `> N` | Khuôn 2 |
| `at most N` / `no more than N` | Tối đa `N` (nhỏ hơn hoặc bằng) | **`H =< N`** |
| `at least N` / `no less than N` | Ít nhất `N` (lớn hơn hoặc bằng) | **`H >= N`** |
| `between A and B (inclusive)` | Nằm trong đoạn `[A, B]` | `H >= A, H =< B` |
| `prime number` | Số nguyên tố | `la_nt(H)` (Phần 4.5) |
| `maximum` / `minimum` | Giá trị lớn nhất / nhỏ nhất | Khuôn 4.5 |
| `k-th element` / `element at index I` | Phần tử thứ `I` | Khuôn 4.2 (`laypt`) |
| `index / position of X` | Tìm vị trí của `X` | Khuôn 4.3 (`vitri`) |
| `count occurrences / frequency of X` | Đếm số lần `X` xuất hiện | Khuôn 4.4 (`dem_xh`) |
| `sorted` / `ascending` / `non-decreasing` | Đã sắp xếp tăng dần | Khuôn 4.6 |
| `append X to the end` | Thêm `X` vào cuối mảng | Khuôn 6.1 (`thempt`) |
| `concatenate / append two lists` | Nối 2 danh sách | Khuôn 7.1 (`noids`) |
| `insert X at position I` | Chèn `X` vào vị trí `I` | Khuôn 6.2 |
| `delete / remove element at position I` | Xóa phần tử ở vị trí `I` | Khuôn 6.3 |
| `remove first occurrence of X` | Xóa lần xuất hiện đầu tiên của `X` | Khuôn 6.4 |
| `remove all occurrences of X` | Xóa tất cả `X` khỏi danh sách | Khuôn 2.2 |
| `replace / substitute X with Y` | Thay mọi `X` bằng `Y` | Khuôn 3.2 |
| `swap elements at positions I and J` | Hoán vị 2 vị trí `I` và `J` | Khuôn 6.5 (`hoanvi`) |
| `reverse a list` | Đảo ngược danh sách | Khuôn 7.2 (`daonguoc`) |
| `palindrome` / `symmetric list` | Danh sách đối xứng | Khuôn 7.3 (`doixung`) |
| `remove duplicates` / `unique elements` | Xóa các phần tử trùng lặp | Khuôn 8.1 |
| `subset` / `intersection` / `union` / `difference` | Tập con / Giao / Hợp / Hiệu | Khuôn 8.2 → 8.5 |

---

## PHẦN 3: BIỂU DIỄN TRI THỨC, LOGIC & QUAN HỆ GIA ĐÌNH

### 3.1. Công thức dịch câu Tiếng Anh sang mệnh đề Prolog
1. **Sự kiện đơn:** *"John likes Mary"* → `likes(john, mary).`
2. **Mọi (All / Every):** *"Every Pompeian is a Roman"* → `roman(X) :- pompeian(X).` *(Đầu câu tiếng Anh nằm bên PHẢI `:-`, kết luận nằm bên TRÁI `:-`!)*
3. **VÀ (and):** *"X assassinates Y if X is Roman, Y is a ruler, and X is not loyal to Y"*
   ```prolog
   assassinates(X, Y) :-
       roman(X),
       ruler(Y),
       not_loyal(X, Y).
   ```
4. **HOẶC (or):** *"X is a parent of Y if X is the father of Y OR X is the mother of Y"* → **Tách thành 2 dòng riêng là an toàn nhất:**
   ```prolog
   parent(X, Y) :- father(X, Y).
   parent(X, Y) :- mother(X, Y).
   ```
5. **Tồn tại (anything that someone...):** *"Anything eaten by someone who is still alive is food"*
   ```prolog
   food(X) :- eats(Y, X), alive(Y).
   ```
6. **Phủ định (not / does not) & Khác nhau (`\=`):** **LUÔN ĐẶT CUỐI CÙNG** sau khi biến đã có giá trị!
   ```prolog
   % X là người ăn chay nếu X là người VÀ X không ăn thịt:
   vegetarian(X) :- person(X), \+ eats(X, meat).
   ```

### 3.2. Bộ mẫu Quan hệ Gia đình (Chuẩn Tiếng Anh hay ra thi)
Giả sử đề cho `father(F, C)`, `mother(M, C)`, `male(X)`, `female(X)` (hoặc `parent(P, C)`):
```prolog
% Cha hoặc mẹ (Parent)
parent(X, Y) :- father(X, Y).
parent(X, Y) :- mother(X, Y).

% Anh/chị/em ruột (Sibling - cùng cha mẹ, khác người)
sibling(X, Y) :-
    parent(P, X),
    parent(P, Y),
    X \= Y.

% Anh/em trai (Brother) & Chị/em gái (Sister)
brother(X, Y) :- sibling(X, Y), male(X).
sister(X, Y)  :- sibling(X, Y), female(X).

% Ông/bà (Grandparent), Ông (Grandfather), Bà (Grandmother)
grandparent(X, Y) :- parent(X, Z), parent(Z, Y).
grandfather(X, Y) :- grandparent(X, Y), male(X).
grandmother(X, Y) :- grandparent(X, Y), female(X).

% Chú/Bác/Cậu (Uncle) & Cô/Dì/Bác gái (Aunt)
uncle(X, Y) :- parent(P, Y), brother(X, P).
aunt(X, Y)  :- parent(P, Y), sister(X, P).

% Anh chị em họ (Cousin - con của hai anh chị em ruột)
cousin(X, Y) :-
    parent(P1, X),
    parent(P2, Y),
    sibling(P1, P2).

% TỔ TIÊN (Ancestor - CÓ ĐỆ QUY, CỰC HAY RA THI!)
ancestor(X, Y) :- parent(X, Y).
ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).

% Hậu duệ (Descendant - ngược lại của ancestor)
descendant(X, Y) :- ancestor(Y, X).
```

---

## PHẦN 4: ĐỆ QUY SỐ HỌC

### 4.1. Giai thừa `factorial(N, F)` ($N!$) & Tổng từ 1 đến N `sum_to(N, S)`
```prolog
factorial(0, 1) :- !.
factorial(N, F) :-
    N > 0,
    N1 is N - 1,
    factorial(N1, F1),
    F is N * F1.

sum_to(0, 0) :- !.
sum_to(N, S) :-
    N > 0,
    N1 is N - 1,
    sum_to(N1, S1),
    S is N + S1.
```

### 4.2. Lũy thừa `power(A, N, P)` ($A^N$)
```prolog
power(_, 0, 1) :- !.
power(A, N, P) :-
    N > 0,
    N1 is N - 1,
    power(A, N1, P1),
    P is A * P1.
```

### 4.3. Fibonacci `fib(N, F)` & Tổ hợp chập K của N `comb(K, N, C)`
```prolog
fib(0, 0) :- !.
fib(1, 1) :- !.
fib(N, F) :-
    N > 1,
    N1 is N - 1,
    N2 is N - 2,
    fib(N1, F1),
    fib(N2, F2),
    F is F1 + F2.

comb(0, _, 1) :- !.
comb(N, N, 1) :- !.
comb(K, N, C) :-
    K > 0, K < N,
    K1 is K - 1,
    N1 is N - 1,
    comb(K1, N1, C1),
    comb(K, N1, C2),
    C is C1 + C2.
```

### 4.4. Ước chung lớn nhất `gcd(A, B, G)` & Bội chung nhỏ nhất `lcm(A, B, M)`
```prolog
gcd(A, 0, A) :- A > 0, !.
gcd(A, B, G) :-
    B > 0,
    R is A mod B,
    gcd(B, R, G).

lcm(A, B, M) :-
    gcd(A, B, G),
    M is (A * B) // G.
```

### 4.5. Kiểm tra Số Nguyên Tố `is_prime(N)` (Rất hay lồng vào bài danh sách!)
```prolog
% Kiểm tra N không chia hết cho số nào từ D trở lên (với D*D =< N)
khong_uoc(N, D) :-
    D * D > N, !.
khong_uoc(N, D) :-
    N mod D =\= 0,
    D1 is D + 1,
    khong_uoc(N, D1).

is_prime(2) :- !.
is_prime(N) :-
    N > 2,
    khong_uoc(N, 2).
```

### 4.6. Tổng các chữ số của 1 số nguyên dương `sum_digits(N, S)` (Ví dụ `1234 -> 10`)
```prolog
sum_digits(0, 0) :- !.
sum_digits(N, S) :-
    N > 0,
    ChuSo is N mod 10,
    ConLai is N // 10,
    sum_digits(ConLai, S1),
    S is S1 + ChuSo.
```

---

## PHẦN 5: 8 KHUÔN VẠN NĂNG XỬ LÝ DANH SÁCH

---

### KHUÔN 1: ĐẾM / TÍNH TỔNG / TÍNH TÍCH / TRUNG BÌNH (CÓ HOẶC KHÔNG CÓ ĐIỀU KIỆN)

#### 1.1. Không có điều kiện (Đếm độ dài, Tính tổng hết, Tính tích hết)
```prolog
% Đếm số phần tử (length):
dem([], 0) :- !.
dem([_|T], N) :-
    dem(T, N1),
    N is N1 + 1.

% Tính tổng toàn bộ danh sách:
tong([], 0) :- !.
tong([H|T], S) :-
    tong(T, S1),
    S is S1 + H.

% Tính tích toàn bộ danh sách (lưu ý rỗng hoặc điều kiện dừng là 1!):
tich([], 1) :- !.
tich([H|T], P) :-
    tich(T, P1),
    P is P1 * H.
```

#### 1.2. Tính tổng / Đếm CÓ ĐIỀU KIỆN (Khuôn Vạn Năng — sửa 2 dòng là ăn mọi đề!)
```prolog
% KHUÔN TÍNH TỔNG CÓ ĐIỀU KIỆN (Ví dụ đang để: tổng các phần tử lẻ)
tong_dk([], 0) :- !.
tong_dk([H|T], S) :-
    abs(H) mod 2 =:= 1, !,     % <<< ĐỔI ĐIỀU KIỆN Ở ĐÂY (VD: H > 0 ; H mod 3 =:= 0 ; is_prime(H)) >>>
    tong_dk(T, S1),
    S is S1 + H.               % <<< NẾU ĐỀ BẢO "ĐẾM" THÌ ĐỔI THÀNH: S is S1 + 1 >>>
tong_dk([_|T], S) :-
    tong_dk(T, S).
```

#### 1.3. Tính trung bình cộng danh sách `average(L, Avg)`
```prolog
average(L, Avg) :-
    tong(L, S),
    dem(L, N),
    N > 0,
    Avg is S / N.              % Dùng '/' để ra số thực (VD: 2.5), dùng '//' nếu đề bắt chia nguyên
```

---

### KHUÔN 2: LỌC MẢNG — `FILTER` (GIỮ PHẦN TỬ THỎA ĐIỀU KIỆN, BỎ PHẦN CÒN LẠI)

#### 2.1. Khuôn Lọc Vạn Năng
```prolog
% Ví dụ đang để: lấy các phần tử nhỏ hơn N (nhohon / less_than)
% Nếu đề không có tham số phụ N (như lọc số chẵn, lọc số nguyên tố) thì bỏ cột N đi!
loc([], _, []) :- !.
loc([H|T], N, [H|T1]) :-
    H < N, !,                  % <<< ĐỔI ĐIỀU KIỆN GIỮ LẠI Ở ĐÂY >>>
    loc(T, N, T1).
loc([_|T], N, T1) :-
    loc(T, N, T1).
```
*Các điều kiện thay thế hay gặp:*
- Lấy số chẵn: `abs(H) mod 2 =:= 0, !,` (bỏ cột `N`)
- Lấy số dương: `H > 0, !,` (bỏ cột `N`)
- Lấy số nằm trong đoạn `[A, B]`: thêm tham số `A, B`, điều kiện `H >= A, H =< B, !,`
- Lấy số nguyên tố: kèm hàm `is_prime` ở Phần 4.5, điều kiện `is_prime(H), !,`

#### 2.2. Xóa TẤT CẢ các phần tử bằng `X` khỏi danh sách `xoa_het(L, X, KQ)`
*(Thực chất là giữ lại các phần tử `H \= X` — hoặc đảo ngược: bằng `X` thì bỏ!)*
```prolog
xoa_het([], _, []) :- !.
xoa_het([X|T], X, T1) :- !,
    xoa_het(T, X, T1).
xoa_het([H|T], X, [H|T1]) :-
    xoa_het(T, X, T1).
```

---

### KHUÔN 3: BIẾN ĐỔI TỪNG PHẦN TỬ — `MAP` (MẢNG RA CÙNG ĐỘ DÀI MẢNG VÀO)

#### 3.1. Biến đổi mọi phần tử theo công thức (VD: bình phương, nhân đôi, cộng K)
```prolog
% Ví dụ: bình phương mọi phần tử trong danh sách ([1, 2, 3] -> [1, 4, 9])
binh_phuong([], []) :- !.
binh_phuong([H|T], [H1|T1]) :-
    H1 is H * H,               % <<< ĐỔI CÔNG THỨC TÍNH H1 TỪ H Ở ĐÂY >>>
    binh_phuong(T, T1).
```

#### 3.2. Thay thế mọi giá trị `X` thành `Y` trong danh sách `thay_gt(L, X, Y, KQ)`
*(Hoặc: đổi mọi số âm thành `0` → thay dòng 2 bằng `H < 0, !, ...` và đặt `0` vào đầu kết quả)*
```prolog
thay_gt([], _, _, []) :- !.
thay_gt([X|T], X, Y, [Y|T1]) :- !,
    thay_gt(T, X, Y, T1).
thay_gt([H|T], X, Y, [H|T1]) :-
    thay_gt(T, X, Y, T1).
```

---

### KHUÔN 4: TÌM KIẾM, LẤY VỊ TRÍ, ĐẾM TẦN SUẤT, MAX / MIN, KIỂM TRA TĂNG DẦN

#### 4.1. Kiểm tra phần tử `X` có thuộc danh sách không `thuoc(X, L)` & Lấy phần tử cuối `pt_cuoi(L, X)`
```prolog
thuoc(X, [X|_]) :- !.
thuoc(X, [_|T]) :-
    thuoc(X, T).

pt_cuoi([X], X) :- !.
pt_cuoi([_|T], X) :-
    pt_cuoi(T, X).
```

#### 4.2. Lấy phần tử ở vị trí `I` (đánh số từ 1) `laypt(L, I, X)`
```prolog
laypt([H|_], 1, H) :- !.
laypt([_|T], I, X) :-
    I > 1,
    I1 is I - 1,
    laypt(T, I1, X).
```

#### 4.3. Tìm vị trí `I` (tính từ 1) của phần tử `X` trong danh sách `vitri(L, X, I)`
*(Nếu muốn lấy vị trí đầu tiên thôi thì giữ `!` ở dòng 1; muốn bấm `;` ra mọi vị trí của `X` thì bỏ `!` ở dòng 1)*
```prolog
vitri([X|_], X, 1) :- !.
vitri([_|T], X, I) :-
    vitri(T, X, I1),
    I is I1 + 1.
```

#### 4.4. Đếm số lần `X` xuất hiện trong danh sách `dem_xh(L, X, C)`
```prolog
dem_xh([], _, 0) :- !.
dem_xh([X|T], X, C) :- !,
    dem_xh(T, X, C1),
    C is C1 + 1.
dem_xh([_|T], X, C) :-
    dem_xh(T, X, C).
```

#### 4.5. Tìm MAX và MIN của danh sách (ĐỀ THI CỰC KỲ HAY HỎI!)
*(Chú ý điều kiện dừng là mảng **1 phần tử `[X]`**, KHÔNG PHẢI mảng rỗng `[]`!)*
```prolog
% Tìm phần tử lớn nhất:
max_ds([X], X) :- !.
max_ds([H|T], H) :-
    max_ds(T, M),
    H >= M, !.
max_ds([_|T], M) :-
    max_ds(T, M).

% Tìm phần tử nhỏ nhất:
min_ds([X], X) :- !.
min_ds([H|T], H) :-
    min_ds(T, M),
    H =< M, !.
min_ds([_|T], M) :-
    min_ds(T, M).
```

#### 4.6. Kiểm tra danh sách có sắp xếp tăng dần không `tang_dan(L)` (`is_sorted`)
```prolog
tang_dan([]) :- !.
tang_dan([_]) :- !.
tang_dan([X, Y|T]) :-
    X =< Y,                    % Đổi thành X < Y nếu tăng ngặt; X >= Y nếu giảm dần
    tang_dan([Y|T]).           % NHỚ giữ lại Y ở đầu đuôi để còn so Y với số kế tiếp!
```

---

### KHUÔN 5: VỊ TRÍ LẺ vs VỊ TRÍ CHẴN & TÁCH 1 MẢNG THÀNH 2 MẢNG

#### 5.1. Lấy phần tử ở vị trí LẺ (1, 3, 5...) vs vị trí CHẴN (2, 4, 6...)
```prolog
% Vị trí LẺ (VD: [2, 4, 3, 1] -> [2, 3]):
pt_vt_le([], []) :- !.
pt_vt_le([X], [X]) :- !.
pt_vt_le([X, _|T], [X|T1]) :-
    pt_vt_le(T, T1).

% Vị trí CHẴN (VD: [2, 4, 3, 1] -> [4, 1], còn [2, 4, 3] -> [4]):
pt_vt_chan([], []) :- !.
pt_vt_chan([_], []) :- !.      % Chỉ còn 1 phần tử (vị trí lẻ) nên bỏ -> trả ra []!
pt_vt_chan([_, Y|T], [Y|T1]) :-
    pt_vt_chan(T, T1).
```

#### 5.2. Tách 1 danh sách thành 2 danh sách (VD: Chẵn riêng, Lẻ riêng `tach_chan_le(L, Chan, Le)`)
*(Đề thi rất thích cho dạng tách 1 mảng ra 2 mảng: chẵn/lẻ, âm/dương, `< N` và `>= N`!)*
```prolog
tach_chan_le([], [], []) :- !.
tach_chan_le([H|T], [H|Chan], Le) :-
    abs(H) mod 2 =:= 0, !,     % <<< ĐỔI ĐIỀU KIỆN NHÓM 1 Ở ĐÂY (VD: H >= 0) >>>
    tach_chan_le(T, Chan, Le).
tach_chan_le([H|T], Chan, [H|Le]) :-
    tach_chan_le(T, Chan, Le).
```

---

### KHUÔN 6: THÊM / CHÈN / XÓA / THAY THẾ / HOÁN VỊ

#### 6.1. Thêm `X` vào ĐẦU vs Thêm `X` vào CUỐI danh sách
```prolog
% Thêm vào ĐẦU (không cần đệ quy!):
them_dau(L, X, [X|L]).

% Thêm vào CUỐI (thempt):
thempt([], X, [X]) :- !.
thempt([H|T], X, [H|T1]) :-
    thempt(T, X, T1).
```

#### 6.2. Chèn `X` vào vị trí `I` (tính từ 1) `chen_vt(L, I, X, KQ)`
*(VD: `chen_vt([10, 20, 30], 2, 99, KQ)` → `KQ = [10, 99, 20, 30]`)*
```prolog
chen_vt(L, 1, X, [X|L]) :- !.
chen_vt([H|T], I, X, [H|T1]) :-
    I > 1,
    I1 is I - 1,
    chen_vt(T, I1, X, T1).
```

#### 6.3. Xóa phần tử ở vị trí `I` (tính từ 1) `xoa_vt(L, I, KQ)`
*(VD: `xoa_vt([10, 20, 30], 2, KQ)` → `KQ = [10, 30]`)*
```prolog
xoa_vt([_|T], 1, T) :- !.
xoa_vt([H|T], I, [H|T1]) :-
    I > 1,
    I1 is I - 1,
    xoa_vt(T, I1, T1).
```

#### 6.4. Xóa lần xuất hiện ĐẦU TIÊN của giá trị `X` `xoa_dau(L, X, KQ)`
*(Khác với `xoa_het` ở Khuôn 2.2: gặp `X` đầu tiên là trả thẳng đuôi `T` rồi dừng luôn, không đệ quy tiếp!)*
```prolog
xoa_dau([], _, []) :- !.
xoa_dau([X|T], X, T) :- !.
xoa_dau([H|T], X, [H|T1]) :-
    xoa_dau(T, X, T1).
```

#### 6.5. Thay phần tử ở vị trí `I` & Hoán vị 2 vị trí `I, J` (`hoanvi`)
```prolog
thaypt([_|T], 1, X, [X|T]) :- !.
thaypt([H|T], I, X, [H|T1]) :-
    I > 1,
    I1 is I - 1,
    thaypt(T, I1, X, T1).

% Kết hợp với laypt ở Khuôn 4.2:
hoanvi(L, I, J, KQ) :-
    laypt(L, I, X),
    laypt(L, J, Y),
    thaypt(L, I, Y, L1),
    thaypt(L1, J, X, KQ).
```

---

### KHUÔN 7: NỐI MẢNG, ĐẢO NGƯỢC, ĐỐI XỨNG (`PALINDROME`), CẮT MẢNG

#### 7.1. Nối 2 danh sách `noids(L1, L2, L3)`
```prolog
noids([], L2, L2) :- !.
noids([H|T], L2, [H|T3]) :-
    noids(T, L2, T3).
```

#### 7.2. Đảo ngược danh sách `daonguoc(L, KQ)` (`reverse`)
*(Cách 1 dùng lại `thempt` cực dễ nhớ: đảo đuôi `T` thành `T1`, rồi nhét `H` ra cuối `T1`!)*
```prolog
daonguoc([], []) :- !.
daonguoc([H|T], KQ) :-
    daonguoc(T, T1),
    thempt(T1, H, KQ).         % Nhớ copy kèm hàm thempt ở Khuôn 6.1 vào bài!
```

#### 7.3. Kiểm tra danh sách đối xứng `doixung(L)` (`palindrome`, VD: `[1, 2, 3, 2, 1]`)
*(Siêu ngắn: một mảng đối xứng khi đảo ngược nó vẫn bằng chính nó!)*
```prolog
doixung(L) :-
    daonguoc(L, L).            % Copy kèm daonguoc + thempt vào bài là xong!
```

#### 7.4. Lấy `K` phần tử đầu tiên `lay_k_dau(L, K, KQ)` & Bỏ `K` phần tử đầu `bo_k_dau(L, K, KQ)`
```prolog
lay_k_dau(_, 0, []) :- !.
lay_k_dau([], _, []) :- !.
lay_k_dau([H|T], K, [H|T1]) :-
    K > 0,
    K1 is K - 1,
    lay_k_dau(T, K1, T1).

bo_k_dau(L, 0, L) :- !.
bo_k_dau([], _, []) :- !.
bo_k_dau([_|T], K, KQ) :-
    K > 0,
    K1 is K - 1,
    bo_k_dau(T, K1, KQ).
```

---

### KHUÔN 8: XÓA TRÙNG LẶP & TẬP HỢP TRÊN 2 DANH SÁCH

> Tất cả các bài ở Khuôn 8 đều dùng lại vị từ phụ **`thuoc(X, L)`** ở Khuôn 4.1 — nhớ chép kèm 2 dòng `thuoc` vào đầu bài!
> ```prolog
> thuoc(X, [X|_]) :- !.
> thuoc(X, [_|T]) :- thuoc(X, T).
> ```

#### 8.1. Xóa các phần tử trùng lặp `xoa_trung(L, KQ)` (`remove_duplicates`)
*(Giữ lại lần xuất hiện đầu tiên theo đúng thứ tự: `[1, 2, 1, 3, 2] -> [1, 2, 3]` — dùng kèm `xoa_het` ở 2.2)*
```prolog
xoa_trung([], []) :- !.
xoa_trung([H|T], [H|T1]) :-
    xoa_het(T, H, T_sach),     % Xóa sạch mọi bản sao của H trong đuôi T
    xoa_trung(T_sach, T1).
```

#### 8.2. Kiểm tra tập con `tap_con(L1, L2)` (`subset`: mọi phần tử của `L1` đều nằm trong `L2`)
```prolog
tap_con([], _) :- !.
tap_con([H|T], L2) :-
    thuoc(H, L2),
    tap_con(T, L2).
```

#### 8.3. Giao của 2 danh sách `giao(L1, L2, KQ)` (`intersection`: vừa thuộc `L1`, vừa thuộc `L2`)
```prolog
giao([], _, []) :- !.
giao([H|T], L2, [H|T1]) :-
    thuoc(H, L2), !,
    giao(T, L2, T1).
giao([_|T], L2, T1) :-
    giao(T, L2, T1).
```

#### 8.4. Hiệu của 2 danh sách `hieu(L1, L2, KQ)` (`difference`: thuộc `L1` nhưng KHÔNG thuộc `L2`)
```prolog
hieu([], _, []) :- !.
hieu([H|T], L2, T1) :-
    thuoc(H, L2), !,           % Nếu H có trong L2 thì BỎ H!
    hieu(T, L2, T1).
hieu([H|T], L2, [H|T1]) :-     % Nếu H không có trong L2 thì GIỮ H!
    hieu(T, L2, T1).
```

#### 8.5. Hợp của 2 danh sách `hop(L1, L2, KQ)` (`union`)
```prolog
% Khi L1, L2 là 2 tập hợp (mỗi danh sách không tự trùng bên trong):
hop([], L2, L2) :- !.
hop([H|T], L2, T1) :-
    thuoc(H, L2), !,           % H đã có sẵn bên L2 rồi nên không thêm lần nữa
    hop(T, L2, T1).
hop([H|T], L2, [H|T1]) :-
    hop(T, L2, T1).

% Mẹo: Nếu bên trong L1 hoặc L2 cũng có số trùng nhau, nối lại rồi xoa_trung là sạch 100%:
% hop(L1, L2, KQ) :- noids(L1, L2, L), xoa_trung(L, KQ).
```

---

## CHIẾN THUẬT 3 BƯỚC KHI ĐỌC MỘT ĐỀ LẠ TRONG PHÒNG THI

1. **Bước 1 — Đọc dòng ví dụ trong đề trước tiên!**
   Ví dụ đề viết dài dòng tiếng Anh nhưng có dòng `?- mystery([1, -2, 3, -4], R). -> R = [1, 0, 3, 0].`
   → Nhìn mảng vào 4 số, mảng ra 4 số (âm biến thành 0) → mở ngay **Khuôn 3 (Biến đổi Map)**!
   - Mảng vào → ra **1 con số** → **Khuôn 1** (Đếm/Tổng/Tích) hoặc **Khuôn 4** (Max/Min/Vị trí).
   - Mảng vào → ra **mảng ngắn hơn** → **Khuôn 2** (Lọc theo giá trị) hoặc **Khuôn 5** (Vị trí chẵn/lẻ) hoặc **Khuôn 6** (Xóa).
   - Mảng vào → ra **2 mảng con** → **Khuôn 5.2** (Tách mảng).
   - Đề cho **2 mảng đầu vào** → **Khuôn 7.1** (Nối) hoặc **Khuôn 8** (Giao/Hợp/Hiệu/Tập con).

2. **Bước 2 — Đặt ĐÚNG tên vị từ và ĐÚNG thứ tự tham số theo đề!**
   Ví dụ đề bắt viết `filter_less(N, L, R)` (đặt `N` đứng trước `L`!) thì nhớ đảo cột `N` lên trước cột `[H|T]` trong khuôn!

3. **Bước 3 — Luôn test đủ 3 ca trong GNU Prolog trước khi nộp:**
   - Ca mảng bình thường (đúng ví dụ của đề).
   - Ca mảng rỗng `[]` hoặc mảng 1 phần tử `[5]`.
   - Bấm **Enter** xem kết quả có chuẩn không, rồi bấm thử **`;`** xem nó có bị chạy bậy ra nghiệm sai hay lặp vô tận không (nếu có nhát cắt `!` như trong các khuôn trên thì bấm `;` sẽ ra `no` ngay lập tức, cực an toàn!).
