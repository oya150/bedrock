# 실행 계획: 데이터베이스가 SQL을 푸는 길을 고르는 법

주문 처리(102)가 주문 장부(103)에 "민지가 산 빵을 알려 주세요"라는 SQL을 보내요. 이 SQL에는 어느 표를 먼저 읽고 무엇을 따라갈지가 적혀 있지 않아요. 그 길은 데이터베이스가 정해요. 이 글은 데이터베이스가 무엇을 보고 길을 고르는지와 고른 길을 들여다보는 법을 다뤄요. 어제까지 금방 돌아오던 SQL이 오늘 느려졌다면 까닭이 이 길에 있을 때가 많아요.

!!! abstract "이 글에서 알게 되는 것"
    1. 같은 SQL도 푸는 길이 여럿이에요. 표를 처음부터 끝까지 훑을 수도 있고 인덱스로 갈 수도 있어요. 표를 어떤 차례로 합칠지도 고를 수 있어요. 길에 따라 읽는 양이 크게 달라요.
    2. 데이터베이스 안에서 길을 고르는 부분(옵티마이저)은 표가 몇 줄인지 같은 숫자를 미리 모아 두고 길마다 읽을 양을 어림해요. 그중 가장 적게 읽는 길을 골라요.
    3. SQL 앞에 `EXPLAIN`을 붙이면 고른 길(실행 계획)이 보여요. 인덱스가 있어도 SQL에서 그 열에 계산을 씌우면 인덱스를 쓰지 못해요.

## 1. 같은 SQL도 푸는 길이 여럿이에요

[1편](01-table-sql.md)에서 SQL로는 "무엇을" 원하는지만 말하고 "어떻게" 찾을지는 데이터베이스가 정한다고 했어요. 이번에는 그 "어떻게"를 들여다봐요.

[3편](03-index.md)처럼 몇 년 치가 쌓여 손님은 1만 명, 주문은 100만 줄이 됐다고 해 볼게요. 민지, 준호, 서연은 그대로 손님 번호 1, 2, 3번이에요. 표는 디스크에 같은 크기 묶음인 쪽으로 나뉘어 담겨요. 한 쪽에 주문 100줄이 들어가서 `orders` 표는 1만 쪽이에요. 민지 주문을 찾는 SQL은 이래요.

```sql
SELECT * FROM orders WHERE customer_id = 1;
```

3편에서 이 SQL을 푸는 길을 둘 봤어요. 아래 그림에서 두 길이 읽는 쪽 수를 비교해 보세요.

![위아래 두 길. 위 다 훑기: 칸 24개짜리 띠가 모두 칠해져 있고 아래에 왼쪽에서 오른쪽으로 가는 화살표와 orders 1만 쪽, 오른쪽에 1만 쪽. 아래 인덱스: 손님 번호 인덱스 상자에서 빨간 화살표 셋이 띠의 흩어진 빨간 칸 셋으로 간다. 나머지 칸은 흐리다. 띠 위에 빨간 글씨 민지 줄이 든 쪽만, 오른쪽에 빨간 103쪽.](img/04/db04-two-paths.svg)
**그림 1.** 표를 다 훑으면 1만 쪽을 읽고 손님 번호 인덱스로 가면 103쪽을 읽어요.
{ .fig-cap }

첫째 길은 표를 첫 쪽부터 끝 쪽까지 다 읽으면서 `customer_id`가 1인 줄을 골라내요. 둘째 길은 손님 번호 인덱스를 따라가요. 인덱스는 손님 번호 순으로 정리해 둔 따로 된 안내예요(B-트리, [알고리즘 11편](../algorithms/11-btree.md)). 인덱스를 세 층 내려가 민지 주문이 어디 있는지 알아내고 민지 주문 100줄이 든 쪽만 읽어요. 그래서 3 더하기 100으로 103쪽이에요.

두 길의 답은 같아요. 읽는 양만 달라요. 이렇게 SQL을 어떤 차례로 풀지 적어 둔 것을 **실행 계획**이라고 해요. "손님 번호 인덱스로 민지 주문이 있는 자리를 찾고 그 줄을 표에서 읽는다"가 실행 계획 하나예요.

## 2. 데이터베이스는 미리 모아 둔 숫자로 읽을 양을 어림해요

그림 1을 보면 인덱스가 있을 때는 늘 인덱스로 가면 될 것 같아요. 그런데 그렇지 않은 SQL도 있어요.

3편에서 빵 번호에는 인덱스를 만들지 않는다고 했어요. 그래도 누가 빵 번호 인덱스를 만들어 뒀다고 해 볼게요. 이번에는 단팥빵 주문을 찾아요.

```sql
SELECT * FROM orders WHERE bread_id = 1;
```

빵은 둘뿐이라서 단팥빵 주문은 50만 줄쯤이에요. 1만 쪽 거의 모두에 단팥빵 주문이 섞여 있어요. 인덱스로 가면 인덱스를 1000쪽쯤 읽고 표도 거의 1만 쪽을 다 읽어요. 인덱스 한 쪽에 항목이 500개 들어가니까 50만 항목은 1000쪽이에요. 아래 막대는 두 길이 읽는 쪽 수예요.

![bread_id = 1 (단팥빵 50만 줄). 막대 둘. 빨간 다 훑기 막대 끝에 빨간 1만. 인덱스 막대는 짧은 인덱스 칸과 긴 표 칸이 이어져 있고 끝에 1만 1천. 오른쪽 위에 읽는 쪽 수.](img/04/db04-bread.svg)
**그림 2.** 단팥빵 주문을 찾을 때는 인덱스 길이 1만 1천 쪽쯤을 읽어서 1만 쪽을 읽는 다 훑기보다 더 읽어요.
{ .fig-cap }

이번에는 다 훑는 길이 나아요. 두 SQL은 꼴이 같아요. 다른 건 찾을 줄이 표에서 얼마나 되느냐예요. 찾을 줄이 표의 아주 작은 몫이면 인덱스 길이 낫고 큰 몫이면 다 훑는 길이 나아요. 어디서 갈리는지는 데이터베이스마다 다르지만 보통 이렇게 골라요.[^cost]

그런데 단팥빵 주문이 몇 줄인지는 SQL을 풀어 봐야 알아요. 그래서 데이터베이스는 미리 모아 둔 숫자로 어림해요. 표가 몇 줄인지, 한 열에 값이 몇 가지인지 같은 숫자예요. 이런 숫자를 통계라고 불러요. 줄이 100만이고 손님 번호가 1만 가지면 번호 하나에 100줄쯤이에요. 빵 번호가 2가지면 번호 하나에 50만 줄쯤이에요.

데이터베이스 안에서 길을 고르는 부분을 **옵티마이저**라고 해요. 옵티마이저는 SQL을 받으면 풀 수 있는 길을 여럿 떠올려요. 통계로 길마다 몇 쪽을 읽을지 어림하고 가장 적게 읽는 길을 실행 계획으로 골라요. 아래 그림은 민지 주문을 찾는 SQL이 왼쪽에서 들어와 옵티마이저를 지나 실행 계획이 되기까지예요.

![왼쪽 SQL 상자에서 화살표가 옵티마이저 상자로 간다. 옵티마이저 안에 다 훑기 칸 옆 1만 쪽, 빨간 인덱스 칸 옆 빨간 103쪽. 아래 통계 상자에 100만 줄 · 손님 번호 1만 가지, 화살표가 옵티마이저로 올라간다. 옵티마이저에서 빨간 화살표가 오른쪽 빨간 실행 계획 인덱스 상자로 가고 다시 화살표가 실행으로 간다.](img/04/db04-optimizer.svg)
**그림 3.** 옵티마이저는 통계로 길마다 읽을 쪽 수를 어림하고 가장 적은 인덱스 길을 실행 계획으로 골라요.
{ .fig-cap }

## 3. EXPLAIN을 붙이면 고른 길이 보여요

옵티마이저가 고른 길은 겉에서 보이지 않아요. 우리에게는 답만 돌아오거든요. 그래서 데이터베이스는 길을 보여 주는 말을 따로 둬요. SQL 앞에 `EXPLAIN`을 붙이면 데이터베이스는 보통 SQL을 풀지 않고 실행 계획만 알려 줘요.

파이썬에 딸려 오는 SQLite로 해 볼게요. SQLite에서는 `EXPLAIN QUERY PLAN`이라고 써요. 다른 데이터베이스는 보통 `EXPLAIN`이라고만 쓰고 보여 주는 모양도 저마다 달라요. 그래도 다 훑는지 인덱스를 쓰는지와 표를 읽는 차례는 거의 다 보여 줘요. 이 절에서 쓸 장부를 만드는 코드는 아래 접힌 칸에 있어요.

??? note "주문 100만 줄짜리 장부 만들기"
    손님 1만 명이 단팥빵이나 식빵을 1~4개씩 주문한 100만 줄을 무작위로 만들어 `bakery_04.db` 파일에 넣어요. 같은 이름 파일이 있으면 먼저 지워요. 몇 초 걸려요. 4절에서 쓸 손님 표와 빵 표도 함께 만들어요.

    ```python
    import os
    import random
    import sqlite3

    if os.path.exists("bakery_04.db"):
        os.remove("bakery_04.db")
    db = sqlite3.connect("bakery_04.db")
    db.executescript("""
    CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE breads(id INTEGER PRIMARY KEY, name TEXT, price INTEGER);
    CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER, bread_id INTEGER, qty INTEGER);
    """)
    names = ["민지", "준호", "서연"] + [f"손님{i}" for i in range(4, 10001)]
    db.executemany("INSERT INTO customers VALUES (?, ?)", enumerate(names, start=1))
    db.execute("INSERT INTO breads VALUES (1, '단팥빵', 2000), (2, '식빵', 4000)")
    db.executemany(
        "INSERT INTO orders(customer_id, bread_id, qty) VALUES (?, ?, ?)",
        ((random.randint(1, 10000), random.randint(1, 2), random.randint(1, 4)) for _ in range(1_000_000)),
    )
    db.commit()
    ```

장부를 열고 실행 계획을 찍어 보는 함수를 하나 만들어요. 그리고 3편처럼 손님 번호 인덱스를 만들기 전과 뒤에 민지 주문을 물어봐요.

```python
import sqlite3

db = sqlite3.connect("bakery_04.db")

def plan(sql):
    for row in db.execute("EXPLAIN QUERY PLAN " + sql):
        print(row[3])            # 넷째 칸에 길이 글로 적혀 있어요

plan("SELECT * FROM orders WHERE customer_id = 1")
db.execute("CREATE INDEX orders_customer ON orders(customer_id)")
plan("SELECT * FROM orders WHERE customer_id = 1")
```

```
SCAN orders
SEARCH orders USING INDEX orders_customer (customer_id=?)
```

첫 줄의 `SCAN`은 표를 처음부터 끝까지 훑는다는 뜻이에요. 둘째 줄의 `SEARCH`는 `orders_customer` 인덱스로 손님 번호가 같은 자리를 찾아간다는 뜻이고요. 같은 SQL인데 인덱스가 생기자 길이 바뀌었어요.

이제 통계가 길을 바꾸는 모습을 봐요. 3편에서는 만들지 않았던 빵 번호 인덱스를 일부러 만들고 "민지가 산 단팥빵"을 물어봐요. 이 SQL은 인덱스 둘 가운데 어느 쪽으로도 갈 수 있어요.

```python
db.execute("CREATE INDEX orders_bread ON orders(bread_id)")
plan("SELECT * FROM orders WHERE customer_id = 1 AND bread_id = 1")
```

```
SEARCH orders USING INDEX orders_bread (bread_id=?)
```

빵 번호 인덱스를 골랐어요. 이 길은 단팥빵 50만 줄을 따라가며 민지 주문인지 하나하나 봐요. 아직 통계가 없어서 SQLite는 두 인덱스가 몇 줄씩 고르는지 몰라요. 그래서 짐작으로 골랐는데 짐작이 빗나갔어요. SQLite는 `ANALYZE`를 부를 때 통계를 모아서 `sqlite_stat1`이라는 표에 적어 둬요. 통계를 모으고 같은 SQL을 다시 물어봐요.

```python
db.execute("ANALYZE")
print(db.execute("SELECT idx, stat FROM sqlite_stat1 WHERE tbl = 'orders' ORDER BY idx").fetchall())
plan("SELECT * FROM orders WHERE customer_id = 1 AND bread_id = 1")
```

```
[('orders_bread', '1000000 500000'), ('orders_customer', '1000000 100')]
SEARCH orders USING INDEX orders_customer (customer_id=?)
```

통계의 앞 수는 표의 줄 수 100만이고 뒤 수는 번호 하나에 줄이 평균 몇 개인지예요. 빵 번호는 50만 줄, 손님 번호는 100줄이에요. 2절에서 어림한 숫자와 같아요. 이 숫자를 본 옵티마이저는 손님 번호 인덱스로 민지 주문 100줄을 찾고 그중 단팥빵만 골라내는 길로 바꿨어요. 아래 그림에서 통계 전과 뒤에 고른 인덱스를 비교해 보세요.

![위에 customer_id = 1 AND bread_id = 1. 점선으로 나뉜 두 쪽. 왼쪽 통계 없음: 손님 번호 인덱스 칸은 흐리고 옆에 물음표, 검은 화살표가 빵 번호 인덱스 칸을 가리키고 옆에 물음표. 오른쪽 빨간 ANALYZE 뒤: 빨간 화살표가 빨간 손님 번호 인덱스 칸을 가리키고 옆에 빨간 100줄, 빵 번호 인덱스 칸은 흐리고 옆에 50만 줄.](img/04/db04-stats.svg)
**그림 4.** 통계가 없을 때는 빵 번호 인덱스를 골랐고 통계를 모은 뒤에는 100줄만 고르는 손님 번호 인덱스로 바꿨어요.
{ .fig-cap }

통계는 모은 때의 숫자예요. 표가 크게 바뀐 다음 통계를 다시 모으지 않으면 옵티마이저는 낡은 숫자로 길을 골라요. 손님이 셋일 때 모은 통계를 손님 1만 명짜리 표에 쓰는 일이 생기는 거예요. 그래서 데이터베이스는 보통 때때로 통계를 다시 모아요.

## 4. 어느 표부터 합칠지도 옵티마이저가 골라요

여는 문단의 SQL로 돌아가 볼게요. "민지가 산 빵"을 알려면 표 셋이 필요해요. 손님 이름은 `customers`에, 주문은 `orders`에, 빵 이름은 `breads`에 있어요. 표를 나눠 두고 번호로 이어 두었다가 필요할 때 `JOIN`으로 합치는 방법은 [2편](02-keys-join.md)에서 봤어요.

```sql
SELECT breads.name, orders.qty
FROM customers
JOIN orders ON orders.customer_id = customers.id
JOIN breads ON breads.id = orders.bread_id
WHERE customers.name = '민지';
```

오늘 주문 일곱 건만 든 장부에서 돌리면 답은 `식빵 1`, `식빵 2`, `단팥빵 2` 세 줄이에요. 100만 줄 장부에서는 어떤 차례로 읽을까요? 여기부터는 표 여럿을 오가니 쪽 수 대신 읽는 줄과 다른 표에서 찾는 횟수로 어림해요. 아래 그림은 두 차례를 나란히 놓은 거예요.

![두 줄. 오른쪽 위에 읽는 줄 + 찾는 횟수. 위 빨간 손님부터: customers 1만 줄 훑기, 화살표, orders 100줄, 화살표, breads 100번, 오른쪽에 빨간 약 1만. 아래 주문부터: orders 100만 줄 훑기, 화살표, customers 100만 번, 화살표, breads 100번, 오른쪽에 약 200만.](img/04/db04-join-order.svg)
**그림 5.** 손님 표부터 읽으면 읽고 찾는 일이 1만 번쯤이고 주문 표부터 읽으면 200만 번쯤이에요.
{ .fig-cap }

손님부터 가는 길은 손님 표 1만 줄을 훑어 민지를 찾아요. 그다음 민지 번호 1로 주문 인덱스를 따라가 주문 100줄쯤을 읽어요. 주문마다 빵 번호로 빵 이름을 찾으면 100번이에요. 모두 더하면 1만 200쯤이에요.

주문부터 가는 길은 주문 100만 줄을 다 훑어요. 줄마다 손님 표에서 그 손님을 찾아 민지인지 봐야 해서 손님 찾기도 100만 번이에요. 빵 찾기 100번을 더하면 200만 번쯤이에요. 조건이 걸린 작은 표부터 읽으면 다음 표에서 찾을 줄이 처음부터 적어요.

SQLite에 물어보면 손님부터 가는 길을 골라요.

```python
plan("""SELECT breads.name, orders.qty
FROM customers
JOIN orders ON orders.customer_id = customers.id
JOIN breads ON breads.id = orders.bread_id
WHERE customers.name = '민지'""")
```

```
SCAN customers
SEARCH orders USING INDEX orders_customer (customer_id=?)
SEARCH breads USING INTEGER PRIMARY KEY (rowid=?)
```

위에서부터 읽는 차례예요. 먼저 손님 표를 다 훑어요. 주문 표는 손님 번호 인덱스로 찾아요. 빵 표는 기본 키인 빵 번호로 찾아요. SQL에서 `FROM orders`를 앞에 적고 `customers`를 뒤로 보내도 실행 계획은 같았어요. SQL에 적은 차례가 읽는 차례를 정하지 않아요. 옵티마이저가 표마다 줄 수와 조건을 보고 다시 정해요.

표가 셋이면 읽는 차례는 3 × 2 × 1 = 6가지예요. 표가 다섯이면 120가지로 빠르게 늘어요. 그래서 옵티마이저는 표가 많으면 차례를 다 따져 보지 않고 가망 있는 몇 가지만 어림하기도 해요.

## 5. 열에 계산을 씌우면 인덱스를 쓰지 못해요

4절에서 고른 길도 손님 표 1만 줄은 다 훑었어요(`SCAN customers`). 이름으로 찾는데 이름 인덱스가 없었거든요. 손님 이름에도 인덱스를 만들어요.

```python
db.execute("CREATE INDEX customers_name ON customers(name)")
plan("SELECT * FROM customers WHERE name = '민지'")
```

```
SEARCH customers USING COVERING INDEX customers_name (name=?)
```

이제 이름 인덱스로 민지를 곧장 찾아요. `COVERING`은 답에 필요한 값이 인덱스에 다 들어 있어서 표를 따로 열지 않아도 된다는 뜻이에요.

그런데 누가 이름 앞뒤에 빈칸이 섞여 들어갔을까 걱정해서 SQL을 이렇게 고쳤다고 해 볼게요. `trim`은 글자 앞뒤의 빈칸을 지우는 함수예요.

```python
plan("SELECT * FROM customers WHERE trim(name) = '민지'")
```

```
SCAN customers
```

인덱스가 그대로 있는데 다시 다 훑어요. 아래 그림에서 왼쪽과 오른쪽이 읽는 줄을 비교해 보세요.

![가운데 점선으로 나뉜 두 쪽. 왼쪽 name = '민지': 이름 인덱스(가나다순) 칸 민지, 서연, 손님10, 손님100, ⋮, 준호. 빨간 화살표가 빨간 민지 칸을 가리키고 나머지는 흐리다. 아래 빨간 1줄. 오른쪽 trim(name) = '민지': customers 표 칸 민지, 준호, 서연, 손님4, 손님5, ⋮. 칸마다 빨간 화살표가 빨간 trim → 민지, trim → 준호 같은 칸으로 간다. 아래 빨간 1만 줄 모두.](img/04/db04-trim.svg)
**그림 6.** `name`으로 찾으면 이름 인덱스에서 민지 한 줄로 곧장 가요. `trim(name)`으로 찾으면 1만 줄 모두 trim을 해 봐야 해요.
{ .fig-cap }

이름 인덱스는 `name` 값을 가나다순으로 정리해 둔 안내예요. 그래서 `name = '민지'`면 '민지' 자리로 곧장 내려가요. `trim(name)`의 값은 이 안내에 없어요. 줄마다 trim을 해 봐야 나와요. 그래서 데이터베이스는 1만 줄을 모두 읽어 하나하나 trim을 하고 '민지'와 맞는지 봐요. `customer_id + 1 = 2`처럼 열에 1을 더해도 같아요. 인덱스는 열 값 그대로의 순서만 알아요.

고치는 법은 계산을 열 쪽에서 찾는 값 쪽으로 옮기는 거예요.

```python
plan("SELECT * FROM customers WHERE name = trim(' 민지 ')")
```

```
SEARCH customers USING COVERING INDEX customers_name (name=?)
```

`trim(' 민지 ')`는 줄과 상관없이 한 번만 하면 '민지'가 돼요. 열 쪽에는 아무 계산도 없으니 다시 인덱스를 써요. 아래 표는 `trim`을 붙인 자리에 따라 갈린 길과 읽는 줄이에요.

![표. 머리줄 WHERE, 고른 길, 읽는 줄. 첫 줄 빨간 trim(name)에 = '민지', SCAN, 1만 줄. 둘째 줄 name = 에 빨간 trim(' 민지 '), SEARCH, 1줄.](img/04/db04-fix.svg)
**그림 7.** `trim`을 열에 씌우면 다 훑고 찾는 값에 씌우면 인덱스로 찾아요.
{ .fig-cap }

데이터베이스에 따라 `trim(name)`처럼 계산한 값으로 인덱스를 따로 만들 수도 있어요. 그래도 먼저 할 일은 길을 보는 거예요. SQL이 느리면 `EXPLAIN`을 붙여 생각지 않은 `SCAN`이 있는지 찾아요.

## 정리

같은 SQL도 푸는 길이 여럿이에요. 민지 주문을 찾을 때 표 1만 쪽을 다 훑을 수도 있고 손님 번호 인덱스로 103쪽만 읽을 수도 있어요. 표 셋을 합칠 때는 손님 표부터 읽으면 읽고 찾는 일이 1만 번쯤이고 주문 표부터 읽으면 200만 번쯤이에요.

길은 데이터베이스 안의 옵티마이저가 골라요. 표가 몇 줄인지, 열에 값이 몇 가지인지 같은 통계로 길마다 몇 쪽을 읽을지 어림하고 가장 적은 길을 실행 계획으로 삼아요. 그래서 100줄을 고르는 손님 번호로 찾을 때는 인덱스로 가고 50만 줄을 고르는 빵 번호로 찾을 때는 보통 다 훑어요. SQLite는 달라서 이때도 인덱스가 있으면 인덱스로 가요. 통계가 없거나 낡으면 옵티마이저도 엉뚱한 길을 골라요.

고른 길은 `EXPLAIN`으로 봐요. `SCAN`은 다 훑기, `SEARCH`는 인덱스나 기본 키로 찾기예요. 인덱스가 있어도 `trim(name)`처럼 열에 계산을 씌우면 인덱스를 쓰지 못하니 계산은 찾는 값 쪽에 씌워요.

지금까지는 장부를 읽기만 했어요. [5편](05-transaction.md)에서는 주문을 적고 재고를 1 줄이는 두 일을 하나로 묶어 다 되거나 하나도 안 되게 하는 법을 볼게요.

### 새로 나온 말

- **실행 계획**: SQL을 어떤 차례로 풀지 적어 둔 것. 민지 주문을 찾는 SQL의 실행 계획은 "손님 번호 인덱스로 찾고 그 줄을 표에서 읽는다"였어요.
- **옵티마이저**: 데이터베이스 안에서 길을 고르는 부분. 표 줄 수 같은 통계로 길마다 읽을 양을 어림해서 실행 계획을 골라요.
- **EXPLAIN**: SQL 앞에 붙여 고른 실행 계획을 보는 말. SQLite에서는 `EXPLAIN QUERY PLAN`이라고 쓰고 `SCAN`이나 `SEARCH`로 길을 알려 줘요.

[^cost]: 실제 데이터베이스는 읽을 쪽이 이미 메모리에 있는지도 따지고 쪽을 차례로 읽는지도 따져서 어림해요. 그래서 갈리는 자리는 데이터베이스마다 달라요. 이 글에서 쓰는 SQLite는 단팥빵처럼 절반을 고르는 SQL에도 인덱스가 있으면 인덱스 길을 골라요.
