% =====================================================================
% BÀI 2.2: CÂY GIA PHẢ
% =====================================================================

% --- a. Biểu diễn cây gia phả bằng Prolog ---

% 1. Giới tính nam: male(X) = "X là nam"
male(james_i).
male(charles_i).
male(charles_ii).
male(james_ii).
male(george_i).

% 2. Giới tính nữ: female(X) = "X là nữ"
female(catherine).
female(elizabeth).
female(sophia).

% 3. Quan hệ cha/mẹ: parent(X, Y) = "X là cha/mẹ của Y"
parent(james_i, charles_i).
parent(james_i, elizabeth).

parent(charles_i, catherine).
parent(charles_i, charles_ii).
parent(charles_i, james_ii).

parent(elizabeth, sophia).

parent(sophia, george_i).

% --- c. Thêm các luật vào chương trình ---

% M là mẹ (mother) của X nếu M là cha/mẹ (parent) của X và M là nữ (female)
mother(M, X) :-
    parent(M, X),
    female(M).

% F là cha (father) của X nếu F là cha/mẹ (parent) của X và F là nam (male)
father(F, X) :-
    parent(F, X),
    male(F).

% X là anh/chị/em (sibling) của Y nếu họ có cùng cha/mẹ (parent) và X khác Y
sibling(X, Y) :-
    parent(P, X),
    parent(P, Y),
    X \= Y.

/* ====================================================================
   b. TRUY VẤN VÀ KẾT QUẢ:

   1. George I có phải là cha/mẹ của Charles I không?
      | ?- parent(george_i, charles_i).
      => no

   2. Cha/mẹ của Charles I là ai?
      | ?- parent(X, charles_i).
      => X = james_i

   3. Ai là con của Charles I?
      | ?- parent(charles_i, X).
      => X = catherine ;
         X = charles_ii ;
         X = james_ii

   Truy vấn thử câu c:
      | ?- mother(M, george_i).       % M = sophia
      | ?- father(F, charles_ii).     % F = charles_i
      | ?- sibling(charles_i, X).     % X = elizabeth
      | ?- sibling(catherine, X).     % X = charles_ii ; X = james_ii
   ==================================================================== */
