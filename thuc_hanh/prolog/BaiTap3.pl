% PHẦN 3 — LẬP TRÌNH ĐỆ QUY


% 3.1. luythua(A, N, K): K = A mũ N, N là số nguyên không âm.
% Quy ước A mũ 0 = 1, bao gồm trường hợp A = 0 trong chương trình này.

luythua(A, N, K) :-
    number(A),
    integer(N), N >= 0,
    luythua_dequy(A, N, K).

luythua_dequy(_, 0, 1).
luythua_dequy(A, N, K) :-
    N > 0,
    N1 is N - 1,
    luythua_dequy(A, N1, K1),
    K is A * K1.

% 3.2. Tháp Hà Nội: chuyển N đĩa từ cọc nguồn sang cọc đích.
% Thứ tự đối số: hanoi(N, Nguon, TrungGian, Dich).
% hanoi(N) dùng ba cọc: trai, giua, phai.

hanoi(N) :-
    hanoi(N, trai, giua, phai).

hanoi(N, Nguon, TrungGian, Dich) :-
    integer(N), N >= 0,
    atom(Nguon), atom(TrungGian), atom(Dich),
    Nguon \= TrungGian,
    Nguon \= Dich,
    TrungGian \= Dich,
    hanoi_chuyen(N, Nguon, TrungGian, Dich).

hanoi_chuyen(0, _, _, _).
hanoi_chuyen(N, Nguon, TrungGian, Dich) :-
    N > 0,
    N1 is N - 1,
    hanoi_chuyen(N1, Nguon, Dich, TrungGian),
    write('Chuyen dia '), write(N),
    write(' tu '), write(Nguon),
    write(' sang '), write(Dich), nl,
    hanoi_chuyen(N1, TrungGian, Nguon, Dich).

% 3.3. fibonacci(N, F): số Fibonacci thứ N.
% Quy ước F(0) = 0, F(1) = 1.
% Dùng đệ quy trực tiếp  N lớn sẽ có nhiều phép tính lặp.

fibonacci(N, F) :-
    integer(N), N >= 0,
    fibonacci_dequy(N, F).

fibonacci_dequy(0, 0).
fibonacci_dequy(1, 1).
fibonacci_dequy(N, F) :-
    N > 1,
    N1 is N - 1,
    N2 is N - 2,
    fibonacci_dequy(N1, F1),
    fibonacci_dequy(N2, F2),
    F is F1 + F2.

% 3.4. tohop(K, N, C): C là số tổ hợp chập K của N phần tử.
% Điều kiện: N, K nguyên, 0 =< K =< N.
% C(N, 0) = C(N, N) = 1.
% C(N, K) = C(N-1, K-1) + C(N-1, K).

tohop(K, N, C) :-
    integer(K), integer(N),
    N >= 0, K >= 0, K =< N,
    tohop_dequy(K, N, C).

tohop_dequy(0, _, 1).
tohop_dequy(K, N, 1) :-
    K > 0,
    K =:= N.
tohop_dequy(K, N, C) :-
    K > 0, K < N,
    K1 is K - 1,
    N1 is N - 1,
    tohop_dequy(K1, N1, C1),
    tohop_dequy(K, N1, C2),
    C is C1 + C2.

/*

Lũy thừa:
     luythua(2, 3, X).
     Kết quả: X = 8.

Tháp Hà Nội:
     hanoi(3).
     In 7 bước chuyển đĩa từ cọc trai sang cọc phai, dùng cọc giua.

     hanoi(3, a, b, c).
     In 7 bước chuyển đĩa từ a sang c, dùng b làm trung gian.

Fibonacci:
     fibonacci(7, X).
     Kết quả: X = 13 (quy ước F(0) = 0, F(1) = 1).

Tổ hợp chập K của N:
    tohop(2, 5, X).
     Kết quả: X = 10.
*/
