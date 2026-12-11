# 트랜잭션: 다 되거나 하나도 안 되게 묶기

계좌 이체는 데이터베이스를 두 번 고쳐요. 보내는 계좌에서 1만 원을 빼고 받는 계좌에 1만 원을 더해요. 빼기만 끝낸 순간 프로그램이 멈추면 1만 원은 어느 계좌에도 없어요.

이 편의 질문은 하나예요. **두 곳을 고치다 중간에 멈추면 데이터는 어떻게 될까요?** 따로 고치면 반만 된 채 남아요. 트랜잭션으로 묶으면 다 되거나 하나도 안 돼요.

!!! abstract "이 글에서 알게 되는 것"
    1. 두 행을 따로 고치면 그 사이에 멈출 때 반만 된 채 남아요. 고치는 순서를 바꿔도 막지 못해요.
    2. `BEGIN`과 `COMMIT` 사이의 일은 한 묶음(트랜잭션)이 되어 다 되거나 하나도 안 돼요. 그만두고 싶으면 `ROLLBACK`으로 모두 되돌려요.
    3. 트랜잭션이 지키는 네 성질을 ACID라고 불러요.

## 1. 따로 고치면 반만 된 채 남아요

계좌 테이블 `accounts`를 하나 만들어요. 테이블은 행과 열로 나눈 데이터 묶음이에요([1편](01-table-sql.md)). 행 하나가 계좌 하나이고 `id`는 행마다 겹치지 않는 번호인 기본 키예요([2편](02-keys-join.md)). 파이썬에 딸려 오는 SQLite로 해요.

```python
import os, sqlite3

if os.path.exists("bank.db"):
    os.remove("bank.db")                  # 다시 돌릴 때마다 처음 상태로
conn = sqlite3.connect("bank.db")
conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER)")
conn.execute("INSERT INTO accounts VALUES (1, 50000), (2, 30000)")
conn.commit()
```

이 코드를 `setup.py`로 저장해 둬요. 1번 계좌에 5만 원, 2번 계좌에 3만 원이 있어요. 이체는 SQL 두 문장이에요.

```sql
UPDATE accounts SET balance = balance - 10000 WHERE id = 1;  -- 1번에서 빼요
UPDATE accounts SET balance = balance + 10000 WHERE id = 2;  -- 2번에 더해요
```

`UPDATE`는 이미 있는 행의 값을 고치는 문장이고 `WHERE id = 1`이 고칠 행을 골라요. 전원을 끊을 수는 없으니 두 문장 사이에서 프로그램을 끝내 볼게요. `os._exit`는 프로그램을 그 자리에서 끝내요.

```python
import os, sqlite3

conn = sqlite3.connect("bank.db", isolation_level=None)   # 문장마다 곧장 확정해요
conn.execute("UPDATE accounts SET balance = balance - 10000 WHERE id = 1")
os._exit(1)                                               # 여기서 멈춰요
conn.execute("UPDATE accounts SET balance = balance + 10000 WHERE id = 2")
```

`isolation_level=None`은 SQLite가 문장 하나를 끝낼 때마다 곧장 파일에 확정하게 하는 설정이에요. 이제 다른 프로그램으로 읽어 보면 이렇게 나와요.

```python
>>> conn = sqlite3.connect("bank.db")
>>> conn.execute("SELECT id, balance FROM accounts").fetchall()
[(1, 40000), (2, 30000)]
```

아래 그림에서 합을 보세요.

![두 accounts 테이블. 왼쪽 이체 전은 id 1 balance 50000, id 2 balance 30000, 아래 합 80000. 가운데 화살표 위에 1번에서 빼기, 아래에 빨간 멈춤. 오른쪽 멈춘 뒤는 1번 balance가 빨간 40000, 2번은 30000, 아래 빨간 합 70000.](img/05/db05-half.svg)
**그림 1.** 빼기만 하고 멈추면 두 계좌의 합이 8만 원에서 7만 원으로 줄어요.
{ .fig-cap }

순서를 바꾸면 어떨까요? 더하기를 먼저 하면 그 사이에 멈출 때 2번 계좌에 없던 1만 원이 생겨요. 어느 쪽을 먼저 해도 두 문장 사이에는 틈이 있어요.

## 2. 트랜잭션으로 묶으면 다 되거나 하나도 안 돼요

틈을 없애려면 데이터베이스에게 "이 두 문장은 한 묶음이에요"라고 알려 주면 돼요. 묶음을 여는 말이 `BEGIN`이고 확정하는 말이 `COMMIT`이에요. `setup.py`를 다시 돌려 처음 상태로 만든 다음 앞의 코드에 `BEGIN` 한 줄을 넣어요.

```python
conn = sqlite3.connect("bank.db", isolation_level=None)
conn.execute("BEGIN")                                     # 묶음을 열어요
conn.execute("UPDATE accounts SET balance = balance - 10000 WHERE id = 1")
os._exit(1)                                               # 같은 자리에서 멈춰요
conn.execute("UPDATE accounts SET balance = balance + 10000 WHERE id = 2")
conn.execute("COMMIT")                                    # 묶음을 확정해요
```

같은 자리에서 멈췄는데 다시 읽으면 처음 그대로예요.

```
[(1, 50000), (2, 30000)]
```

`COMMIT`까지 가지 못한 묶음은 통째로 없던 일이 됐어요. 이미 끝낸 첫 `UPDATE`도요. 아래 그림에서 두 줄의 결과를 비교해 보세요.

![두 줄. 위 줄 묶지 않음: 1번 −10000 상자, 빨간 가위표와 멈춤, 흐린 2번 +10000 상자, 화살표 뒤 결과 1번 빨간 40000, 2번 30000, 빨간 반만 됨. 아래 줄 트랜잭션: 둥근 네모 안에 BEGIN, 1번 −10000, 빨간 가위표와 멈춤, 흐린 2번 +10000, 흐린 COMMIT, 화살표 뒤 결과 1번 50000, 2번 30000, 처음 그대로.](img/05/db05-compare.svg)
**그림 2.** 같은 자리에서 멈춰도 묶지 않으면 반만 남고 트랜잭션으로 묶으면 처음 그대로예요.
{ .fig-cap }

이렇게 여러 일을 묶어 다 되거나 하나도 안 되게 하는 단위를 **트랜잭션**(transaction)이라고 해요. 트랜잭션을 확정하는 것을 **커밋**이라고 불러요. 커밋 전에 멈추면 묶음 전체가 없던 일이 되고 커밋한 다음에는 두 문장의 결과가 함께 남아요. 그래서 이체 프로그램은 커밋이 끝난 다음에 "이체했어요"라고 답해요.

데이터베이스는 멈췄던 묶음을 어떻게 알아보고 되돌릴까요? 그 방법은 [6편](06-wal.md)에서 로그로 풀어요.

## 3. `ROLLBACK`으로 하던 일을 스스로 되돌려요

트랜잭션은 멈출 때만 쓰지 않아요. 하다가 그만두고 싶을 때도 써요. 1번 계좌에서 6만 원을 보내려는데 잔액이 5만 원뿐이면 빼고 나서 -1만 원이 돼요. 이때 `COMMIT` 대신 `ROLLBACK`을 보내면 데이터베이스가 묶음 안에서 한 일을 모두 되돌려요.

```sql
BEGIN;
UPDATE accounts SET balance = balance - 60000 WHERE id = 1;   -- 50000 → -10000
ROLLBACK;                                                     -- 빼기를 없던 일로
```

파이썬에서는 `with conn:`으로 감싸요. 블록을 무사히 나가면 커밋하고 블록 안에서 예외가 나면 롤백해요.

```python
conn = sqlite3.connect("bank.db")
try:
    with conn:                      # 끝나면 커밋, 예외가 나면 롤백
        conn.execute("UPDATE accounts SET balance = balance - 60000 WHERE id = 1")
        (balance,) = conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()
        if balance < 0:
            raise ValueError("잔액이 모자라요")
        conn.execute("UPDATE accounts SET balance = balance + 60000 WHERE id = 2")
except ValueError as e:
    print(e)
print(conn.execute("SELECT id, balance FROM accounts").fetchall())
```

```
잔액이 모자라요
[(1, 50000), (2, 30000)]
```

이미 끝낸 빼기를 되돌리는 코드를 따로 짤 필요가 없어요. 데이터베이스가 묶음을 시작할 때 모습으로 돌려놓아요.

## 4. 트랜잭션이 지키는 네 성질을 ACID라고 불러요

데이터베이스 책에는 트랜잭션이 지키는 네 성질이 늘 함께 나와요. 영어 첫 글자를 따서 **ACID**(에이시드)라고 불러요.

- **원자성**(Atomicity): 묶음은 다 되거나 하나도 안 돼요. 더 쪼갤 수 없는 알갱이(원자)처럼 다룬다는 뜻이에요. 2절에서 본 성질이에요.
- **일관성**(Consistency): 트랜잭션은 정해 둔 규칙을 어긴 상태로는 끝나지 않아요. 3절에서는 "잔액은 0보다 작아지지 않는다"를 프로그램이 확인했어요. 테이블을 만들 때 `CHECK`로 걸어 두면 데이터베이스가 직접 지켜요.
- **격리성**(Isolation): 동시에 도는 트랜잭션들이 서로의 반쯤 한 일에 휘둘리지 않아요. [7편](07-locks-isolation.md)에서 봐요.
- **지속성**(Durability): 커밋했다고 답한 일은 전원이 나가도 남아요. [6편](06-wal.md)에서 봐요.

`CHECK`를 건 테이블에서 3절의 이체를 다시 해 볼게요. 이번에는 더하기를 먼저 해요.

```python
conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
# … 1번 50000, 2번 30000을 넣고 커밋 …
try:
    with conn:
        conn.execute("UPDATE accounts SET balance = balance + 60000 WHERE id = 2")
        conn.execute("UPDATE accounts SET balance = balance - 60000 WHERE id = 1")  # 규칙 위반
except sqlite3.IntegrityError as e:
    print(e)
print(conn.execute("SELECT id, balance FROM accounts").fetchall())
```

```
CHECK constraint failed: balance >= 0
[(1, 50000), (2, 30000)]
```

둘째 문장이 규칙을 어기자 데이터베이스가 오류를 냈어요. `with conn:`이 그 오류를 보고 롤백해서 먼저 끝낸 더하기도 사라졌어요. 원자성과 일관성이 함께 일한 거예요.

## 정리

두 행을 따로 고치면 그 사이에 멈출 때 반만 된 채 남아요. 빼기만 남으면 돈이 사라지고 더하기만 남으면 돈이 생겨서 순서로는 막지 못해요. 트랜잭션은 `BEGIN`과 `COMMIT` 사이의 일을 한 묶음으로 다뤄서 다 되거나 하나도 안 되게 해요. 커밋 전에 멈추면 묶음 전체가 없던 일이 되고 하다가 그만두고 싶으면 `ROLLBACK`으로 되돌려요. 파이썬에서는 `with conn:`이 이 일을 맡아요. 트랜잭션이 지키는 네 성질은 원자성, 일관성, 격리성, 지속성이고 줄여서 ACID라고 불러요.

이 편에서는 커밋한 일이 남는다고만 했어요. [6편](06-wal.md)에서는 커밋했다는 답을 받은 일이 정전 뒤에도 왜 남아 있는지 봐요.

### 새로 나온 말

- **트랜잭션**: 여러 일을 묶어 다 되거나 하나도 안 되게 하는 단위. 1번에서 빼기와 2번에 더하기를 한 묶음으로 처리했어요.
- **커밋** / **롤백**: 트랜잭션을 확정하는 것 / 트랜잭션 안에서 한 일을 모두 되돌리는 것. 잔액이 모자란 이체는 롤백했어요.
- **ACID**: 트랜잭션이 지키는 네 성질: 원자성, 일관성, 격리성, 지속성.
