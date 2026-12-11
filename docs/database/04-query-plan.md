# 실행 계획: 데이터베이스가 SQL을 풀 길을 고르는 법

데이터베이스에 보내는 SQL(무엇을 원하는지 말하는 언어) 한 줄이 어제까지는 눈 깜짝할 새 돌아왔는데 오늘 갑자기 느려졌어요. SQL도 그대로이고 인덱스도 그대로예요. 바뀐 건 데이터베이스가 그 SQL을 푸는 길이에요.

이 편의 질문은 하나예요. **데이터베이스는 같은 SQL을 어떤 길로 풀지 어떻게 정할까요?** 답을 미리 말하면 모아 둔 숫자로 길마다 읽을 양을 어림해서 가장 싸 보이는 길을 골라요. 그 숫자가 낡으면 길을 잘못 골라요.

!!! abstract "이 글에서 알게 되는 것"
    1. 같은 SQL도 테이블을 다 읽는 길과 인덱스로 가는 길처럼 푸는 길이 여럿이고 길마다 읽는 양이 크게 달라요.
    2. 데이터베이스 안에서 길을 고르는 부분(옵티마이저)은 행 수와 값 분포를 모아 둔 숫자(통계)로 읽을 양을 어림해요. SQL 앞에 `EXPLAIN`을 붙이면 고른 길이 보여요.
    3. 통계가 낡거나 열에 계산을 씌우면 엉뚱한 길로 가요. 통계는 `ANALYZE`로 다시 모아요.

## 1. 같은 SQL도 푸는 길이 여럿이에요

회원 100만 명이 든 `users` 테이블(행과 열로 나눈 데이터 묶음)이 있어요. 열은 `id`, `email`, `country`이고 회원 90만 명이 한국(`KR`), 스무 명이 뉴질랜드(`NZ`)예요. `country`에는 인덱스가 있어요. 인덱스는 한 열의 값을 순서대로 정리하고 행의 자리를 적어 둔 목록이에요([3편](03-index.md)). 두 SQL은 값만 달라요.

```sql
SELECT * FROM users WHERE country = 'NZ';
SELECT * FROM users WHERE country = 'KR';
```

길은 둘이에요. 테이블을 처음부터 끝까지 다 읽는 전체 훑기와 인덱스로 행 자리를 찾아 그 행만 읽는 길이에요. 데이터베이스는 디스크를 같은 크기 묶음인 페이지 단위로 읽어요. 페이지 하나에 행이 100개 들어간다고 하면 테이블은 1만 페이지예요. 아래 그림에서 두 SQL이 각 길로 읽는 페이지 수를 비교해 보세요.

![country = 'NZ'에서는 전체 훑기 1만, 빨간 인덱스 23. country = 'KR'에서는 빨간 전체 훑기 1만, 인덱스 90만이고 이 막대는 끊어 그렸다.](img/04/db04-paths.svg)
**그림 1.** NZ는 인덱스 길이 23페이지로 싸고 KR은 전체 훑기가 1만 페이지로 싸요.
{ .fig-cap }

NZ는 인덱스 3페이지를 내려가 스무 행이 든 페이지만 읽으면 끝나요. KR은 인덱스로 가면 90만 행마다 그 행이 든 페이지를 찾아가야 해요. 같은 페이지를 몇 번씩 다시 읽어서 90만 번이에요. 이럴 땐 1만 페이지를 차례로 다 읽는 쪽이 싸요. 테이블 여럿을 이어 읽는 조인(두 테이블에서 값이 맞는 행끼리 이어 붙여 읽는 것)에서는 어느 테이블부터 읽을지도 길마다 달라요.

## 2. 옵티마이저는 통계로 어림해서 길을 골라요

KR이 90만 행인지는 SQL을 풀어 봐야 알아요. 그래서 데이터베이스는 테이블 행 수와 값 분포를 미리 모아 둬요. 이 숫자를 **통계**라고 해요. 통계로 길마다 읽을 양을 어림하고 가장 싸 보이는 길을 고르는 부분이 **옵티마이저**(optimizer)예요.

![SQL에서 화살표가 옵티마이저 상자로 간다. 상자 안에 전체 훑기 1만, 빨간 인덱스 23. 아래 통계 상자에서 화살표가 옵티마이저로 올라간다. 옵티마이저에서 빨간 화살표가 빨간 실행 계획 상자로 간다.](img/04/db04-optimizer.svg)
**그림 2.** 옵티마이저는 통계로 길마다 읽을 양을 어림하고 싼 길을 실행 계획으로 골라요.
{ .fig-cap }

옵티마이저가 고른 길을 **실행 계획**이라고 해요. SQL 앞에 `EXPLAIN`을 붙이면 데이터베이스는 SQL을 풀지 않고 실행 계획만 보여 줘요. PostgreSQL에서 보면 이렇게 나와요.

```
EXPLAIN SELECT * FROM users WHERE country = 'NZ';
 Index Scan using users_country on users  (cost=0.42..45.68 rows=33 width=33)
EXPLAIN SELECT * FROM users WHERE country = 'KR';
 Seq Scan on users  (cost=0.00..20824.00 rows=899400 width=33)
```

`Index Scan`은 인덱스로 찾는 길이고 `Seq Scan`은 전체 훑기예요. `rows`는 옵티마이저가 어림한 행 수이고 `cost`는 어림한 비용이에요. 꼴이 같은 SQL인데 값에 따라 길이 갈렸어요.[^sqlite]

## 3. 통계가 낡으면 어제 빠르던 SQL이 느려져요

통계는 모은 때의 숫자예요. 이 테이블이 처음엔 여러 나라 회원 10만 명이었고 KR 회원은 1명이었다고 해 볼게요. 통계를 그때 모았고 그 뒤에 KR 회원이 90만 명 늘었어요. PostgreSQL에서 KR을 찾는 실행 계획이 이렇게 바뀌어요.

```
-- KR 회원이 1명일 때 모은 통계
 Index Scan using users_country on users  (cost=0.42..8.44 rows=1 width=32)
-- ANALYZE users; 로 통계를 다시 모은 뒤
 Seq Scan on users  (cost=0.00..20824.00 rows=899400 width=33)
```

낡은 통계를 믿은 옵티마이저는 KR이 1행(`rows=1`)이라고 어림하고 인덱스 길을 골랐어요. 실제로는 90만 행을 하나씩 찾아가요. 그림 1의 90만짜리 길이에요. 행이 적던 어제는 빨랐는데 오늘은 느려요. `ANALYZE`로 통계를 다시 모으면 어림이 90만 행으로 바뀌고 전체 훑기로 돌아와요.

PostgreSQL은 행이 많이 바뀐 테이블의 통계를 때때로 스스로 다시 모아요. 이 예에서는 보이려고 그 기능을 꺼 뒀어요. 켜 둬도 다시 모으기 전까지는 낡은 숫자로 골라요. SQLite는 `ANALYZE`를 부를 때만 통계를 모아요. 데이터를 한꺼번에 많이 넣었다면 `ANALYZE`를 한 번 불러요.

## 4. 열에 계산을 씌우면 인덱스를 못 써요

통계가 맞아도 SQL 꼴 때문에 인덱스를 못 쓸 때가 있어요. 대문자가 섞여 들어온 메일 주소도 찾으려고 `lower`(글자를 소문자로 바꾸는 함수)를 씌운 경우예요. 파이썬 `sqlite3`로 해 볼게요. SQLite에서는 `EXPLAIN QUERY PLAN`이라고 써요.

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, country TEXT)")
conn.execute("CREATE INDEX users_email ON users(email)")

def plan(sql):                        # 고른 길만 찍어요
    for row in conn.execute("EXPLAIN QUERY PLAN " + sql):
        print(row[3])

plan("SELECT * FROM users WHERE email = 'kim@example.com'")
plan("SELECT * FROM users WHERE lower(email) = 'kim@example.com'")
```

```
SEARCH users USING INDEX users_email (email=?)
SCAN users
```

`SEARCH`는 인덱스로 찾는 길이고 `SCAN`은 전체 훑기예요. 아래 그림에서 두 SQL이 읽는 행을 비교해 보세요.

![왼쪽 email = 'kim@…'에서는 가나다순 email 인덱스의 kim@example.com 한 줄만 빨갛고 화살표가 그 줄을 가리킨다. 아래 1행으로 곧장. 오른쪽 lower(email) = 'kim@…'에서는 users 테이블의 행마다 빨간 화살표가 lower로 간다. 아래 100만 행 모두.](img/04/db04-lower.svg)
**그림 3.** `email`로 찾으면 인덱스에서 한 행으로 곧장 가고 `lower(email)`로 찾으면 행마다 `lower`를 해 봐야 해요.
{ .fig-cap }

인덱스에는 `email` 값이 그대로 순서대로 있어요. `lower(email)`의 값은 인덱스에 없어서 행마다 계산해 봐야 알아요. 그래서 데이터베이스는 모든 행을 읽어요. `id + 1 = 100`처럼 열에 더하기만 해도 같아요.

고치는 길은 둘이에요. 저장할 때 소문자로 맞춰 두고 `email = 'kim@example.com'`으로 찾아요. 아니면 계산한 값으로 인덱스를 만들어요.

```python
conn.execute("CREATE INDEX users_email_lower ON users(lower(email))")
plan("SELECT * FROM users WHERE lower(email) = 'kim@example.com'")
# SEARCH users USING INDEX users_email_lower (<expr>=?)
```

SQL이 느리면 먼저 `EXPLAIN`을 붙여 생각지 않은 `SCAN`이나 `Seq Scan`이 있는지 봐요.

## 정리

같은 SQL도 전체 훑기와 인덱스처럼 푸는 길이 여럿이고 길마다 읽는 양이 크게 달라요. 옵티마이저는 통계로 길마다 읽을 양을 어림해 가장 싸 보이는 길을 실행 계획으로 골라요. 그래서 스무 행을 찾을 때는 인덱스로 가고 90만 행을 찾을 때는 전체 훑기로 가요. 고른 길은 `EXPLAIN`(SQLite는 `EXPLAIN QUERY PLAN`)으로 봐요. 통계가 낡으면 길을 잘못 골라 어제 빠르던 SQL이 느려지니 `ANALYZE`로 다시 모아요. 열에 계산을 씌우면 인덱스를 못 써요.

지금까지는 읽기만 했어요. [5편](05-transaction.md)에서는 두 곳을 고치다 중간에 멈추면 데이터가 어떻게 되는지 봐요.

### 새로 나온 말

- **옵티마이저**: SQL을 풀 길 가운데 가장 싸 보이는 길을 고르는 데이터베이스의 부분. NZ는 인덱스로, KR은 전체 훑기로 골랐어요.
- **통계**: 옵티마이저가 길을 고를 때 쓰는, 테이블 행 수와 값 분포를 미리 모아 둔 숫자. KR이 1명일 때 모은 통계가 낡아서 길을 잘못 골랐어요.
- **실행 계획**: 옵티마이저가 고른 길. SQL 앞에 `EXPLAIN`을 붙이면 보여요.

[^sqlite]: SQLite는 기본 설정에서 값마다 행 수를 따로 어림하지 않아서 두 SQL 모두 인덱스로 가요.
