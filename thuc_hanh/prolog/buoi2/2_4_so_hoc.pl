% =====================================================================
% BÀI 2.4: SỐ HỌC
% =====================================================================

% 1. Tính n!: giai_thua(N, R)
giai_thua(0, 1).
giai_thua(N, R) :-
    N > 0,
    N1 is N - 1,
    giai_thua(N1, R1),
    R is R1 * N.

% 2. Tính số Fibonacci thứ N: fibo(N, R)
fibo(1, 1).
fibo(2, 1).
fibo(N, R) :-
    N > 2,
    N1 is N - 1,
    N2 is N - 2,
    fibo(N1, R1),
    fibo(N2, R2),
    R is R1 + R2.

% 3. Kiểm tra số nguyên tố: prime(P)
divide(N, P) :-
    P mod N =:= 0.
divide(N, P) :-
    P mod N =\= 0,
    N * N < P,
    N1 is N + 1,
    divide(N1, P).

prime(2) :- !.
prime(P) :-
    P > 2,
    \+ divide(2, P).

% 4. Tìm ước chung lớn nhất của 2 số A và B: gcd(A, B, D)
gcd(A, 0, A) :-
    A > 0, !.
gcd(0, B, B) :-
    B > 0, !.
gcd(A, B, D) :-
    B > 0,
    R is A mod B,
    gcd(B, R, D).

% 5. Kiểm tra hai số nguyên tố cùng nhau: coprime(A, B)
coprime(A, B) :-
    gcd(A, B, 1).

% 6. Tính hàm Euler phi(M, R): đếm số nguyên dương K (1 <= K < M) nguyên tố cùng nhau với M
phi(1, 1) :- !.
phi(M, R) :-
    M > 1,
    M1 is M - 1,
    dem_coprime(M1, M, R).

dem_coprime(0, _, 0) :- !.
dem_coprime(K, M, R) :-
    K > 0,
    coprime(K, M), !,
    K1 is K - 1,
    dem_coprime(K1, M, R1),
    R is R1 + 1.
dem_coprime(K, M, R) :-
    K > 0,
    K1 is K - 1,
    dem_coprime(K1, M, R).

/* ====================================================================
   CHẠY THỬ:
   | ?- giai_thua(5, R).        % R = 120
   | ?- fibo(5, R).             % R = 5
   | ?- prime(7).               % yes
   | ?- prime(9).               % no
   | ?- gcd(36, 63, D).         % D = 9
   | ?- coprime(35, 64).        % yes
   | ?- phi(10, R).             % R = 4 (các số: 1, 3, 7, 9)
   | ?- phi(1, R).              % R = 1
   ==================================================================== */
