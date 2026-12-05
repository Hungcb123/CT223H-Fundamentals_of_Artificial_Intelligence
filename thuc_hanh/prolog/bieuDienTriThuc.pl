thuc_an(ga).
thuc_an(tao).
thuc_an(X) :- an(Y, X), con_song(Y).
an(bill, dau_phong).
con_song(bill).
an(john) :- thuc_an(X).
an(sue, X) :- an(bill, X).

% Query
/*
thuc_an(X).
an(john, dauphong).
an(sue, X).
an(Y, X).
*/

% Bai 2
nguoi(marcus).
pompeian(marcus).
la_ma(X) :- pompeian(X).
lanh_chua(ceasar).
am_sat(X, Y) :- la_ma(X), lanh_chua(Y), khong_trung_thanh(X, Y).
khong_trung_thanh(marcus, ceasar).

/*
am_sat(marcus, ceasar).
la_ma(X).
lanh_chua(X).
am_sat(X, Y).
*/

% Bai 3 a
cha(C, X).
me(M, X).
tuoi(X, T).
cung_cha_mẹ(X, Y):- 
    cha(C, X), cha(C, Y),
    me(M, X), cha(M, Y),
    X \= Y.

nam(X).
nu(X).

% X la anh ruot cua Y
anh_ruot(X, Y):-
    cha(C, X), cha(C, Y),
    me(M, X), me(M, Y),
    nam(X), 
    tuoi(X, TX), tuoi(Y, TY), TX > TY.
% X la chi ruot cua Y
chi_ruot(X, Y):-
    cha(C, X), cha(C, Y),
    me(M, X), me(M, Y),
    nu(X), 
    tuoi(X, TX), tuoi(Y, TY), TX > TY.
% X la em trai ruot cua Y
em_trai_ruot(X, Y):-
    cha(C, X), cha(C, Y),
    me(M, X), me(M, Y),
    nam(X), 
    tuoi(X, TX), tuoi(Y, TY), TX < TY.
% X la em gai ruot cua Y
em_gai_ruot(X, Y):-
    cha(C, X), cha(C, Y),
    me(M, X), me(M, Y),
    nu(X), 
    tuoi(X, TX), tuoi(Y, TY), TX < TY.

% Bai 3 b

vo(X, Y).
chong(X, Y).

% X la chu cua Y
chu(X, Y):-
    cha(C, Y),
    em_trai_ruot(X, C),
    nam(X),
    tuoi(X, TX), tuoi(Y, TY),
    TX > TY.

bac_trai(X, Y):-
    cha(C, Y),
    anh_ruot(X, C),
    nam(X),
    tuoi(X, TX), tuoi(Y, TY),
    TX > TY.