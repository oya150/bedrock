# 기본 키와 조인: 한 곳에 적고 이어서 읽기

도서관이 대출 기록을 `loans` 테이블(행과 열로 나눈 데이터 묶음, [1편](01-table-sql.md)) 하나에 담아요. 행마다 빌린 회원의 이름과 이메일, 책 제목을 적어요. 한 회원이 책을 열 권 빌리면 그 회원의 이메일이 열 행에 들어가요. 그 회원이 이메일을 바꾸면 열 행을 다 고쳐야 해요.

이 편의 질문은 하나예요. **같은 정보를 여러 행에 적어 두면 무엇이 문제일까요?** 답을 미리 말하면 고칠 때 하나만 빠뜨려도 값이 어긋나요. 그래서 테이블을 나눠 값은 한 곳에만 두고 번호로 가리켜요. 읽을 때는 번호가 맞는 행끼리 다시 이어 붙여요.

!!! abstract "이 글에서 알게 되는 것"
    1. 같은 값이 여러 행에 있으면 바꿀 때 다 고쳐야 하고 하나만 빠뜨려도 값이 둘이 돼요.
    2. 회원 정보는 회원 테이블에 한 번만 적어요. 회원마다 겹치지 않는 번호(기본 키)를 붙이고 대출 행에는 그 번호만 적어요(외래 키). 데이터베이스는 없는 번호를 받지 않아요.
    3. 읽을 때는 `JOIN`으로 번호가 맞는 행끼리 이어 붙여요.

## 1. 같은 값을 여러 행에 적으면 고칠 때 빠뜨려요

대출 기록 네 행이 있어요. 하늘 회원이 세 권, 바다 회원이 한 권을 빌렸어요.

```python
import sqlite3

conn = sqlite3.connect("loans_one.db")        # 테이블 하나에 다 담는 판
conn.execute("CREATE TABLE loans (id INTEGER, member_name TEXT, member_email TEXT, book_title TEXT)")
conn.executemany("INSERT INTO loans VALUES (?, ?, ?, ?)", [
    (1, "하늘", "sky@example.com", "어린 왕자"),
    (2, "바다", "sea@example.com", "모모"),
    (3, "하늘", "sky@example.com", "데미안"),
    (4, "하늘", "sky@example.com", "모모"),
])
```

하늘 회원이 이메일을 `sky2@example.com`으로 바꿨어요. 하늘의 대출 행을 찾아 고치다 4번 행을 빠뜨렸다고 해 볼게요. 이미 있는 행의 값을 고치는 SQL은 `UPDATE … SET`이에요.

```sql
UPDATE loans SET member_email = 'sky2@example.com' WHERE id IN (1, 3);
```

아래 그림에서 빨간 곳을 보세요.

![loans 테이블. 머리 줄은 id, member_name, member_email, book_title. 1 하늘 sky2@example.com 어린 왕자 옆에 고침, 2 바다 sea@example.com 모모, 3 하늘 sky2@example.com 데미안 옆에 고침, 4 하늘 sky@example.com 모모. 4번 행의 sky@example.com이 빨갛고 옆에 빨간 글씨 그대로.](img/02/db02-stale.svg)
**그림 1.** 하늘의 행 셋 가운데 둘만 고쳐지고 4번 행은 옛 이메일로 남았어요.
{ .fig-cap }

이제 하늘의 이메일을 물으면 답이 둘 나와요. `DISTINCT`는 겹치는 결과를 하나로 줄여요.

```sql
SELECT DISTINCT member_email FROM loans WHERE member_name = '하늘';
-- ('sky2@example.com',), ('sky@example.com',)
```

어느 쪽이 맞는지는 테이블만 봐서 알 수 없어요. 그럼 `WHERE member_name = '하늘'`로 한꺼번에 고치면 되지 않을까요? 이름이 같은 회원이 둘이면 다른 사람의 행까지 바뀌어요. 이름은 겹칠 수 있고 바뀔 수도 있어서 회원 한 명을 짚는 값으로 쓸 수 없어요.

## 2. 테이블을 나누고 기본 키로 가리켜요

문제의 뿌리는 "하늘의 이메일"이라는 사실 하나를 세 행에 적은 데 있어요. 그래서 회원 정보는 `members` 테이블에 회원마다 한 행씩 한 번만 적어요. `loans`에는 이름과 이메일 대신 회원 번호 `member_id`만 적어요.

```python
conn = sqlite3.connect("library.db")          # 테이블을 나누는 판
conn.execute("PRAGMA foreign_keys = ON")      # SQLite는 외래 키 검사를 켜야 해요(3절)
conn.execute("""CREATE TABLE members (
    id    INTEGER PRIMARY KEY,
    name  TEXT,
    email TEXT)""")
conn.execute("""CREATE TABLE loans (
    id         INTEGER PRIMARY KEY,
    book_title TEXT,
    member_id  INTEGER REFERENCES members(id))""")
conn.executemany("INSERT INTO members VALUES (?, ?, ?)", [
    (1, "하늘", "sky@example.com"),
    (2, "바다", "sea@example.com"),
])
conn.executemany("INSERT INTO loans VALUES (?, ?, ?)", [
    (1, "어린 왕자", 1), (2, "모모", 2), (3, "데미안", 1), (4, "모모", 1),
])
```

`members`의 `id`처럼 행마다 붙는, 겹치지 않고 바뀌지 않는 값을 **기본 키**(primary key)라고 해요. 만들 때 `PRIMARY KEY`라고 적어 둔 열이에요. 겹치지 않으니 번호 하나로 행 하나가 정해져요. 바뀌지 않으니 다른 테이블이 그 번호를 적어 두고 오래 가리킬 수 있어요. 이름으로는 할 수 없던 두 가지예요. 겹치는 값은 데이터베이스가 막아 줘요. 바꾸지 않는 것은 테이블을 쓰는 쪽이 지키는 약속이에요.

아래 그림에서 빨간 화살표가 어디로 모이는지 보세요. 화살표는 `member_id` 값이 가리키는 행으로 가요.

![왼쪽 loans 테이블 id, book_title, member_id 네 행 1 어린 왕자 1, 2 모모 2, 3 데미안 1, 4 모모 1. member_id 열 아래에 외래 키. member_id 값 1인 세 자리가 빨갛고 빨간 화살표 셋이 오른쪽 members 테이블의 1 하늘 sky2@example.com 행으로 모인다. 2번 대출에서는 회색 화살표가 2 바다 행으로 간다. members의 id 열 아래에 기본 키.](img/02/db02-keys.svg)
**그림 2.** 하늘이 빌린 세 행이 모두 `members`의 1번 행을 가리켜요. 하늘의 이메일은 그 한 행에만 있어요.
{ .fig-cap }

이제 이메일이 바뀌면 한 행만 고쳐요.

```sql
UPDATE members SET email = 'sky2@example.com' WHERE id = 1;   -- 한 행만 바뀌어요
```

하늘의 대출 세 행은 회원 1번을 가리키기만 해서 고칠 것이 없어요. 빠뜨릴 행이 처음부터 없어요. 책 제목 "모모"도 두 행에 있죠. 책도 같은 까닭으로 `books` 테이블로 나눌 수 있어요. 이 편에서는 회원만 나눴어요.

## 3. 외래 키는 없는 번호를 막아요

`loans`의 `member_id`처럼 다른 테이블의 기본 키를 적어 둔 열을 **외래 키**(foreign key)라고 해요. 만들 때 `REFERENCES members(id)`로 어느 테이블의 어느 열을 가리키는지 적어 뒀어요. 이렇게 적어 두면 데이터베이스가 번호를 지켜 줘요. 아래 두 문장은 모두 오류를 내요.

```sql
INSERT INTO members VALUES (1, '구름', 'cloud@example.com');
-- sqlite3.IntegrityError: UNIQUE constraint failed: members.id   ← 1번 회원은 이미 있어요
INSERT INTO loans VALUES (5, '모모', 9);
-- sqlite3.IntegrityError: FOREIGN KEY constraint failed          ← 9번 회원은 없어요
```

첫 문장은 기본 키가 겹쳐서 막혀요. 둘째 문장은 외래 키가 가리킬 행이 없어서 막혀요. 막지 않으면 누가 빌렸는지 알 수 없는 대출 행이 남아요.

SQLite에서는 외래 키 검사가 꺼진 채로 시작해요. 그래서 연결을 열 때마다 `PRAGMA foreign_keys = ON`을 보내야 해요. 빼먹으면 둘째 문장도 그냥 들어가요. PostgreSQL에서는 외래 키를 늘 검사해요.

## 4. 읽을 때는 JOIN으로 이어 붙여요

나누고 나니 `loans`만 봐서는 누가 빌렸는지 보이지 않아요. 숫자 1만 있거든요. 읽을 때는 `loans.member_id`와 `members.id`가 같은 행끼리 이어 붙여요. 이것이 **조인**(JOIN)이에요. 두 테이블에서 값이 맞는 행끼리 이어 붙여 읽는 것이에요.

```python
rows = conn.execute("""
    SELECT loans.id, members.name, members.email, loans.book_title
    FROM loans
    JOIN members ON loans.member_id = members.id
""").fetchall()
for row in rows:
    print(row)
# (1, '하늘', 'sky2@example.com', '어린 왕자')
# (2, '바다', 'sea@example.com', '모모')
# (3, '하늘', 'sky2@example.com', '데미안')
# (4, '하늘', 'sky2@example.com', '모모')
```

`JOIN members ON …`은 `loans`의 행마다 `member_id`와 같은 `id`를 가진 `members` 행을 찾아 옆에 붙이라는 말이에요. 열 이름 앞의 `loans.`와 `members.`는 어느 테이블의 열인지 밝혀요. 두 테이블 모두 `id` 열이 있어서 밝혀야 해요. 4번 대출 하나만 떼어 보면 아래처럼 붙어요.

![위 loans 한 행 4 모모 1에서 member_id 1이 빨갛다. 빨간 화살표가 아래 members 한 행 1 하늘 sky2@example.com의 id 1로 간다. 맨 아래 빨간 결과 한 행 4 하늘 sky2@example.com 모모.](img/02/db02-join.svg)
**그림 3.** 4번 대출의 `member_id` 1이 `members`의 1번 행과 맞아서 결과 한 행이 돼요.
{ .fig-cap }

결과는 1절의 테이블 하나와 같은 모양이에요. 다른 점은 이메일이 모두 새 값이라는 거예요. 1절에서 옛 값으로 남았던 4번 행도 이제 `members`의 한 행을 읽어 와요.

SQL에는 "값이 맞는 행끼리 붙여 줘"까지만 적었어요. 행마다 짝을 어떤 차례로 찾을지는 데이터베이스가 정해요([4편](04-query-plan.md)).

## 정리

같은 정보를 여러 행에 적어 두면 바꿀 때 다 고쳐야 하고 하나만 빠뜨려도 값이 둘이 돼요. 그래서 테이블을 나눠 회원 정보는 `members`에 한 번만 적고 `loans`에는 회원 번호만 적었어요. 행마다 붙는, 겹치지 않고 바뀌지 않는 값이 기본 키이고 다른 테이블의 기본 키를 적어 둔 열이 외래 키예요. 데이터베이스는 겹치는 기본 키와 없는 번호를 받지 않아요. 나눈 테이블은 `JOIN`으로 값이 맞는 행끼리 이어 붙여 읽어요.

`JOIN`과 `WHERE`는 맞는 행을 찾으려고 테이블을 뒤져요. [3편](03-index.md)에서는 100만 행 테이블에서 한 행을 찾는데 왜 느린지 봐요.

### 새로 나온 말

- **기본 키**(primary key): 행마다 붙는, 겹치지 않고 바뀌지 않는 값. `members`의 `id`예요.
- **외래 키**(foreign key): 다른 테이블의 기본 키를 적어 둔 열. `loans`의 `member_id`예요.
- **조인**(JOIN): 두 테이블에서 값이 맞는 행끼리 이어 붙여 읽는 것. 4번 대출에 하늘의 이름과 이메일을 붙였어요.
