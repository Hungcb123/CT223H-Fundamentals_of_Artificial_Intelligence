% =====================================================================
% BÀI 2.5: DANH SÁCH
% =====================================================================

% 1. Đếm số phần tử của một danh sách: count(L, N)
count([], 0).
count([_|T], N) :-
    count(T, N1),
    N is N1 + 1.

% 2. Kiểm tra phần tử X có trong danh sách L không: member1(X, L)
% (Đặt thêm member1 để tránh xung đột built-in member/2 trong GNU Prolog nếu có)
member1(X, [X|_]).
member1(X, [Y|L]) :-
    X \= Y,
    member1(X, L).

% 3. Thêm phần tử X vào cuối danh sách L: push_back(X, L, R)
push_back(X, [], [X]).
push_back(X, [H|T], [H|R1]) :-
    push_back(X, T, R1).

% 4. Nối hai danh sách L1 và L2: add_list(L1, L2, R)
add_list([], L2, L2).
add_list([H|T], L2, [H|R1]) :-
    add_list(T, L2, R1).

% 5. Đảo thứ tự của một danh sách: reverse_list(L, R)
reverse_list([], []).
reverse_list([H|T], R) :-
    reverse_list(T, R1),
    push_back(H, R1, R).

% 6. Đếm số phần tử của danh sách L có giá trị bằng X: count(X, L, N)
count(_, [], 0).
count(X, [X|T], N) :-
    !,
    count(X, T, N1),
    N is N1 + 1.
count(X, [Y|T], N) :-
    X \= Y,
    count(X, T, N).

% 7. Loại bỏ các phần tử trùng nhau (giữ lần xuất hiện đầu tiên): unique(L, R)
% Ví dụ: unique([1, 2, 1, 4, 3], R) => R = [1, 2, 4, 3]
xoa_het(_, [], []).
xoa_het(X, [X|T], R) :-
    !,
    xoa_het(X, T, R).
xoa_het(X, [H|T], [H|R]) :-
    X \= H,
    xoa_het(X, T, R).

unique([], []).
unique([H|T], [H|R]) :-
    xoa_het(H, T, T_sach),
    unique(T_sach, R).

% 8. Tìm tất cả các ước nguyên tố của N: prime_factors(N, R)
% (Đề in prime-factors(315, R) => trong Prolog chuẩn không dùng dấu '-' trong tên vị từ,
% nên định nghĩa prime_factors(N, R) và hỗ trợ thêm 'prime-factors'(N, R))
tim_uoc_nt(1, _, []) :- !.
tim_uoc_nt(N, F, [F|R]) :-
    N > 1,
    N mod F =:= 0, !,
    N1 is N // F,
    tim_uoc_nt(N1, F, R).
tim_uoc_nt(N, F, R) :-
    N > 1,
    F * F =< N, !,
    F1 is F + 1,
    tim_uoc_nt(N, F1, R).
tim_uoc_nt(N, _, [N]) :-
    N > 1.

prime_factors(N, R) :-
    N > 1,
    tim_uoc_nt(N, 2, R).

'prime-factors'(N, R) :-
    prime_factors(N, R).

/* ====================================================================
   CHẠY THỬ:
   | ?- count([1, 3, 5, 2, 6, 3], N).          % N = 6
   | ?- member1(2, [3, 4, 2, 5, 7]).           % yes
   | ?- push_back(8, [5, 6, 7], R).            % R = [5, 6, 7, 8]
   | ?- add_list([1, 2, 3], [4, 5], R).        % R = [1, 2, 3, 4, 5]
   | ?- reverse_list([1, 2, 3], R).            % R = [3, 2, 1]
   | ?- count(3, [2, 3, 4, 3, 5, 3], N).       % N = 3
   | ?- unique([1, 2, 1, 4, 3], R).            % R = [1, 2, 4, 3]
   | ?- prime_factors(315, R).                 % R = [3, 3, 5, 7]
   ==================================================================== */
