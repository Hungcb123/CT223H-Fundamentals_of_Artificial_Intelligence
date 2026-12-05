
thuc_an(ga).
thuc_an(tao).
thuc_an(X) :-
    con_song(Y),
    an(Y, X).

an(bill, dau_phong).
an(john, X) :-
    thuc_an(X).
an(sue, X) :-
    an(bill, X).

con_song(bill).


/*
thuc_an(X).

an(john, dau_phong).

an(sue, X).

an(Nguoi, Mon).
*/

% PHẦN 2.2 — MARCUS VÀ CEASAR

nguoi(marcus).

pompeian(marcus).

la_ma(X) :-
    pompeian(X).

lanh_chua(ceasar).

khong_trung_thanh(marcus, ceasar).

am_sat(X, Y) :-
    nguoi(X),
    la_ma(X),
    lanh_chua(Y),
    khong_trung_thanh(X, Y).




/*
am_sat(marcus, ceasar).

la_ma(X).

lanh_chua(X).

am_sat(X, Y).
*/

% PHẦN 2.3 — QUAN HỆ GIA ĐÌNH THEO CÁCH XƯNG HÔ MIỀN NAM

cha(minh, an).
cha(minh, binh).

me(lan, an).
me(lan, binh).

vo(lan, minh).

chong(X, Y) :-
    vo(Y, X).

nam(minh).
nam(an).
nam(binh).

nu(lan).

tuoi(an, 24).
tuoi(binh, 21).

cung_cha_me(X, Y) :-
    cha(C, X), cha(C, Y),
    me(M, X), me(M, Y),
    X \= Y.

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

% b. Chú, bác trai, cậu.

chu(X, Y) :-
    cha(C, Y),
    em_trai_ruot(X, C).

bac_trai(X, Y) :-
    cha(C, Y),
    anh_ruot(X, C).

cau(X, Y) :-
    me(M, Y),
    cung_cha_me(X, M),
    nam(X).

% c. Cô, dì, mợ, thím, bác gái.

co(X, Y) :-
    cha(C, Y),
    cung_cha_me(X, C),
    nu(X).

di(X, Y) :-
    me(M, Y),
    cung_cha_me(X, M),
    nu(X).

mo(X, Y) :-
    cau(C, Y),
    vo(X, C).

thim(X, Y) :-
    chu(C, Y),
    vo(X, C).

bac_gai(X, Y) :-
    bac_trai(B, Y),
    vo(X, B).

% d. Ông nội, ông ngoại.

ong_noi(X, Y) :-
    cha(C, Y),
    cha(X, C).

ong_ngoai(X, Y) :-
    me(M, Y),
    cha(X, M).

% e. Bà nội, bà ngoại.

ba_noi(X, Y) :-
    cha(C, Y),
    me(X, C).

ba_ngoai(X, Y) :-
    me(M, Y),
    me(X, M).

% f. Cha vợ, mẹ vợ, cha chồng, mẹ chồng.

cha_vo(X, Y) :-
    vo(V, Y),
    cha(X, V).

me_vo(X, Y) :-
    vo(V, Y),
    me(X, V).

cha_chong(X, Y) :-
    chong(C, Y),
    cha(X, C).

me_chong(X, Y) :-
    chong(C, Y),
    me(X, C).



/*

anh_ruot(X, binh).         % X = an.
chi_ruot(X, binh).
em_trai_ruot(X, an).       % X = binh.
  em_gai_ruot(X, an).
  chu(X, an).
bac_trai(X, an).
cau(X, an).
co(X, an).
di(X, an).
mo(X, an).
thim(X, an).
bac_gai(X, an).
ong_noi(X, an).
ong_ngoai(X, an).
ba_noi(X, an).
ba_ngoai(X, an).
cha_vo(X, minh).
me_vo(X, minh).
cha_chong(X, lan).
me_chong(X, lan).
*/
