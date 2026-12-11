# 로드밸런서: 서버 여러 대에 요청 나누기

서버 한 대가 한꺼번에 처리할 수 있는 요청에는 한도가 있어요. CPU와 메모리가 정해져 있으니까요. 그래서 같은 프로그램을 띄운 서버를 세 대로 늘렸어요. 그런데 브라우저는 `example.com`을 DNS에 물어 받은 주소 하나로만 요청을 보내요.

이 편의 질문은 하나예요. **서버를 여러 대로 늘리면 요청을 어떻게 나눌까요?** 답을 미리 말하면 서버들 앞에 하나를 더 세우고 그 주소 하나로 요청을 받아요. 그것이 요청마다 서버 하나를 골라 넘기고 멈춘 서버는 목록에서 빼요.

!!! abstract "이 글에서 알게 되는 것"
    1. 부르는 쪽은 앞에 선 로드밸런서의 주소 하나만 알아요. 로드밸런서는 서버들에 차례대로 돌리거나 지금 맡은 연결이 가장 적은 서버로 보내요.
    2. 로드밸런서는 서버마다 살아 있는지 계속 묻고 답이 없는 서버를 목록에서 빼요. 요청이 어느 서버로 갈지 모르니 로그인 상태 같은 것은 따로 저장소에 둬요.
    3. 주소와 포트만 보고 넘기는 로드밸런서(L4)와 HTTP 요청을 열어 경로까지 보는 로드밸런서(L7)가 있어요.

## 1. 부르는 쪽은 로드밸런서 주소 하나만 알아요

서버 세 대에 `10.0.0.11`, `10.0.0.12`, `10.0.0.13`을 줬어요. 셋 다 사설 주소(집·회사 안에서만 쓰고 인터넷에서는 쓰지 않는 IP 주소)라서 바깥에서는 닿지 않아요([2편](02-nat.md)). 바깥에서 닿는다 해도 브라우저마다 "당신은 server2로 가세요"라고 따로 알려 줄 길이 마땅치 않아요.

그래서 서버들 앞에 하나를 더 세워요. 바깥 주소 `203.0.113.10`은 이것만 갖고 DNS도 `example.com`을 이 주소로 알려 줘요. 이것이 요청을 받아 서버 셋 가운데 하나에 넘겨요. 주소 하나로 요청을 받아 서버 여러 대에 나눠 넘기는 것을 **로드밸런서**(load balancer)라고 해요. 아래 그림에서 화살표는 요청이 가는 길이에요.

![왼쪽 브라우저 세 상자에서 가운데 빨간 로드밸런서 203.0.113.10으로 화살표가 모인다. 로드밸런서에서 세로 점선 너머 오른쪽 server1 10.0.0.11, server2 10.0.0.12, server3 10.0.0.13으로 화살표가 갈라진다. 점선 왼쪽 위에 바깥, 오른쪽 위에 사설 주소.](img/04/sn04-front.svg)
**그림 1.** 부르는 쪽은 `203.0.113.10` 하나만 알고 그 뒤의 서버 셋은 로드밸런서가 골라요.
{ .fig-cap }

방화벽(들어오고 나가는 연결을 규칙 표에 맞춰 들이거나 막는 것, [3편](03-firewall.md))도 이제 로드밸런서 앞에서 443번 하나만 열면 돼요.

## 2. 차례대로 돌리거나 연결이 가장 적은 서버로 보내요

로드밸런서가 요청을 받으면 누구에게 넘길지 정해야 해요. 가장 쉬운 방법은 차례대로 돌리기예요. 파이썬으로 로드밸런서를 흉내 내서 18024번에 띄웠어요(전체 코드는 아래 심화 상자에 있어요). 서버를 고르는 줄은 이것뿐이에요.

```python
healthy = ["server1", "server2", "server3"]    # 요청을 넘길 목록
turn = itertools.count()                       # 0, 1, 2, 3, …
name = healthy[next(turn) % len(healthy)]      # 요청마다 다음 차례 서버
```

`curl`로 네 번 부르면 서버마다 자기 이름을 돌려줘요.

```
$ for i in 1 2 3 4; do curl -s http://localhost:18024/; echo; done
server1
server2
server3
server1
```

이렇게 차례대로 돌리는 방법을 **라운드 로빈**(round robin)이라고 해요. 로드밸런서는 다음 차례만 기억하면 돼서 가벼워요. 요청마다 드는 일이 비슷하면 서버 셋이 거의 같은 양을 맡아요.

그럼 요청마다 드는 일이 다르면 어떨까요? 오래 걸리는 요청 셋이 server1에 몰려 아직 처리 중이어도 라운드 로빈은 차례가 오면 또 server1에 넘겨요. 그래서 서버마다 지금 맡은 연결 수를 세어 두고 가장 적은 서버에 넘기기도 해요. 이 방법을 **최소 연결**(least connections)이라고 해요.

```python
active = {"server1": 3, "server2": 1, "server3": 0}   # 지금 맡은 연결 수
name = min(active, key=active.get)                    # server3
```

![왼쪽 새 요청에서 로드밸런서로 화살표. 로드밸런서에서 server1, server2, 빨간 server3으로 화살표 셋이 가고 server3으로 가는 것만 빨갛다. 서버마다 오른쪽에 맡은 연결 상자가 3개, 1개, 0개 있고 연결 3, 연결 1, 빨간 연결 0.](img/04/sn04-least.svg)
**그림 2.** 맡은 연결이 0개인 server3이 새 요청을 받아요.
{ .fig-cap }

오래 걸리는 요청을 맡은 서버는 연결 수가 줄지 않으니 새 요청이 저절로 비켜 가요.

## 3. 헬스 체크로 멈춘 서버를 목록에서 빼요

server2가 멈췄는데 로드밸런서가 모르면 차례가 올 때마다 server2에 넘겨요. 요청 셋 가운데 하나가 실패해요. 그래서 로드밸런서는 서버마다 `/health` 같은 주소로 몇 초마다 요청을 보내 살아 있는지 물어요. 이것을 **헬스 체크**(health check)라고 해요.

흉내 낸 로드밸런서에 1초마다 묻는 헬스 체크를 넣고 server2를 멈춘 다음 `curl`로 불렀어요. 로드밸런서가 찍은 줄도 차례대로 끼워 넣었어요.

```
server1 200
bad gateway 502          ← 아직 목록에 있는 server2에 넘겼어요
server3 200
목록에서 뺌: server2      ← 세 번 잇따라 답이 없어서
server3 200
server1 200
```

502는 로드밸런서가 넘긴 서버에게서 답을 받지 못했다는 상태 코드예요. 상태 코드는 응답이 어떻게 됐는지 알리는 세 자리 수이고 첫 자리 5는 서버 쪽 잘못이에요([네트워크 4편](../network/04-http.md)). 목록에서 뺀 뒤로는 server1과 server3만 번갈아 받아요. 아래 그림에서 로드밸런서가 들고 있는 목록을 보세요.

![왼쪽 로드밸런서 아래에 목록 1, 2, 3이 있고 빨간 2에 빗금이 그어져 있다. 로드밸런서에서 오른쪽 서버 셋으로 회색 점선 /health 화살표가 간다. server1과 server3 옆에는 체크 표시이고 실선 요청 화살표도 간다. 흐린 점선 server2 옆에는 빨간 가위표와 답 없음.](img/04/sn04-health.svg)
**그림 3.** 헬스 체크에 답하지 않은 server2를 목록에서 빼서 요청은 server1과 server3으로만 가요.
{ .fig-cap }

한 번 답이 없다고 바로 빼지는 않아요. 잠깐 바빠서 늦었을 수도 있으니까요. 그렇다고 너무 오래 기다리면 빼기 전까지 넘긴 요청이 실패해요. 멈춘 서버와 느린 서버는 밖에서 똑같아 보여서 묻는 간격과 횟수로 고를 수밖에 없어요([분산 시스템 6편](../distributed/06-failure-detection.md)). server2가 다시 답하기 시작하면 목록에 다시 넣어요. 로드밸런서 자신도 멈출 수 있어서 보통 두 대를 두고 하나가 멈추면 다른 하나가 그 주소를 이어받아요.

## 4. 로그인 상태는 서버 한 대에 두지 않아요

요청이 어느 서버로 갈지 모르니 생기는 문제가 있어요. 사용자가 로그인하자 server1이 "이 사용자는 로그인했음"을 자기 메모리에 적었어요. 다음 요청은 server2로 갔어요. server2 메모리에는 그 기록이 없어서 다시 로그인하라고 해요. 아래 그림의 왼쪽과 오른쪽을 비교해 보세요.

![가운데 점선으로 나뉜 두 쪽. 왼쪽 서버 메모리에: 요청 1이 server1로 가고 server1 안에 로그인함. 요청 2가 server2로 가고 server2 안은 빨간 점선 상자에 물음표. 오른쪽 따로 저장소에: server1과 server2가 선으로 저장소 원통에 이어지고 원통 안에 빨간 로그인함.](img/04/sn04-session.svg)
**그림 4.** 로그인 상태를 서버 메모리에 두면 server2가 모르고 따로 저장소에 두면 어느 서버든 같은 상태를 봐요.
{ .fig-cap }

고치는 길은 둘이에요. 하나는 같은 사용자를 늘 같은 서버로 보내는 거예요. 로드밸런서가 첫 응답의 쿠키(서버가 준 값을 브라우저가 다음 요청마다 실어 보내는 것)에 서버 표시를 넣고 다음 요청부터 그 표시대로 보내요. 쉽지만 server1이 멈추면 그 사용자들의 로그인 상태도 함께 사라져요.

다른 하나는 그림 오른쪽처럼 로그인 상태를 모든 서버가 함께 보는 저장소(데이터베이스나 Redis 같은 것)에 두는 거예요. 서버는 사용자에 대해 아무것도 기억하지 않고 요청마다 저장소에서 꺼내 써요. 그래서 어느 서버가 받아도 되고 서버를 늘리거나 빼기도 쉬워요. 보통 이쪽을 골라요.

## 5. L4는 주소와 포트만 보고 L7은 경로까지 봐요

서버를 쓰임새대로 나눴다고 해 볼게요. `/api`로 시작하는 요청은 API 서버들로 가고 나머지는 화면을 내주는 웹 서버들로 가야 해요. 로드밸런서가 이렇게 가르려면 HTTP 요청(메서드·경로·헤더·본문을 정해진 꼴로 적은 부탁) 안의 경로를 읽어야 해요. 아래 그림에서 두 로드밸런서가 무엇을 읽는지 보세요.

![점선으로 나뉜 위아래 두 줄. 위 L4: 연결 상자에 203.0.113.10:443이 있고 아래는 내용 안 봄으로 가려져 있다. 로드밸런서에서 server1, server2, server3으로 회색 화살표. 아래 L7: 요청 상자 GET 빨간 /api/items. 로드밸런서에서 빨간 화살표가 빨간 API 서버로 가고 옆에 빨간 /api, 회색 점선 화살표가 웹 서버로 가고 옆에 나머지.](img/04/sn04-layer.svg)
**그림 5.** L4는 주소와 포트만 보고 아무 서버에 넘기고 L7은 경로 `/api`를 읽어 API 서버에 넘겨요.
{ .fig-cap }

주소와 포트만 보고 연결째 넘기는 쪽을 **L4 로드밸런서**, HTTP 요청을 열어 보고 넘기는 쪽을 **L7 로드밸런서**라고 해요. 숫자는 네트워크가 하는 일을 층으로 나눈 번호에서 왔어요. 4층은 TCP와 포트를 다루고 7층은 HTTP처럼 프로그램끼리 정한 약속을 다뤄요. 2절에서 흉내 낸 로드밸런서는 HTTP 요청을 받아 다시 보냈으니 L7이에요.

L4는 내용을 읽지 않아서 가볍고 빨라요. L7은 경로나 헤더로 요청을 가를 수 있는 대신 HTTPS를 풀어야 읽을 수 있어요. 그래서 L7 로드밸런서가 인증서를 들고 TLS(주고받는 데이터를 암호화하고 상대가 진짜인지 확인하는 약속)를 맡아요([1편](01-tls.md)). L4는 잠긴 연결을 그대로 넘겨서 TLS는 서버들이 풀어요. 쿠버네티스에서는 [Service](../kubernetes/09-service.md)가 주소 하나로 받아 파드들에 나눠 주고 [Ingress](../kubernetes/20-ingress.md)가 경로를 읽어 나눠요.

??? info "심화: 로드밸런서 흉내 내기"
    2절과 3절의 출력을 직접 만들어 보고 싶을 때 보면 돼요. 서버 셋과 로드밸런서를 한 파이썬 프로그램 안의 스레드로 흉내 냈어요. 서버 셋은 운영체제가 골라 준 빈 포트에서 기다리고 로드밸런서는 18024번에서 기다려요.

    ```python
    import itertools, threading, time, urllib.request
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    def backend(name):                               # 서버 한 대를 흉내 내요
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = b"ok" if self.path == "/health" else name.encode()
                self.send_response(200); self.end_headers()
                self.wfile.write(body)
            def log_message(self, *args): pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)   # 빈 포트를 아무거나 받아요
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server

    def get(name, path):
        port = servers[name].server_address[1]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=0.5) as r:
            return r.read()

    servers = {name: backend(name) for name in ["server1", "server2", "server3"]}
    healthy = list(servers)                          # 요청을 넘길 목록
    turn = itertools.count()

    def health_check():
        fails = {name: 0 for name in servers}
        while True:
            for name in servers:
                try:
                    get(name, "/health")
                    fails[name] = 0
                    if name not in healthy:
                        healthy.append(name); print("목록에 넣음:", name)
                except OSError:
                    fails[name] += 1
                    if fails[name] == 3 and name in healthy:   # 세 번 잇따라 답이 없으면
                        healthy.remove(name); print("목록에서 뺌:", name)
            time.sleep(1)                            # 1초마다 물어요

    class LoadBalancer(BaseHTTPRequestHandler):
        def do_GET(self):
            name = healthy[next(turn) % len(healthy)]   # 살아 있는 서버만 차례대로
            try:
                body, code = get(name, self.path), 200
            except OSError:
                body, code = b"bad gateway", 502     # 넘긴 서버가 답하지 않았어요
            self.send_response(code); self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args): pass

    threading.Thread(target=health_check, daemon=True).start()
    lb = ThreadingHTTPServer(("127.0.0.1", 18024), LoadBalancer)
    threading.Thread(target=lb.serve_forever, daemon=True).start()

    time.sleep(1)
    s2 = servers["server2"]; s2.shutdown(); s2.server_close()     # server2를 멈춰요
    time.sleep(10)
    ```

    마지막 세 줄 가운데 `server2를 멈춰요` 줄을 빼고 돌리면 2절의 출력이 나오고 넣고 돌리면 3절의 출력이 나와요. 다른 터미널에서 `curl -s -w " %{http_code}\n" http://localhost:18024/`로 불러 보세요. 프로그램은 10초 뒤에 저절로 끝나요.

## 정리

서버를 여러 대로 늘려도 부르는 쪽은 로드밸런서 주소 하나만 알아요. 로드밸런서는 라운드 로빈으로 차례대로 돌리거나 최소 연결로 가장 덜 바쁜 서버를 고르고 헬스 체크로 멈춘 서버를 목록에서 빼요. 요청이 어느 서버로 갈지 모르니 로그인 상태는 서버 메모리에 두지 않고 따로 저장소에 둬요. L4는 주소와 포트만 보고 넘기고 L7은 HTTP 요청을 열어 경로까지 보고 넘겨요.

이 편으로 서버 네트워크 갈래를 닫아요. 지나가는 컴퓨터가 읽거나 고치지 못하게 TLS로 암호화하고 인증서로 서버가 진짜임을 보였어요([1편](01-tls.md)). 집·회사 안은 사설 주소를 쓰고 NAT가 바깥 주소로 바꿔 내보낸 뒤 표를 보고 답을 돌려줬어요([2편](02-nat.md)). 방화벽은 규칙 표로 필요한 문만 열었고([3편](03-firewall.md)) 이 편에서 그 문으로 들어온 요청을 서버 여러 대에 나눴어요. 쿠버네티스 안에서 파드가 주소를 받는 길은 [쿠버네티스 19편](../kubernetes/19-pod-network.md), 파드끼리 오갈 길을 막고 여는 규칙은 [21편](../kubernetes/21-network-policy.md)에서 이어 봐요.

### 새로 나온 말

- **로드밸런서**(load balancer): 주소 하나로 요청을 받아 서버 여러 대에 나눠 넘기는 것. `203.0.113.10`이 server1~3 앞에 섰어요.
- **라운드 로빈**(round robin): 서버에 차례대로 돌아가며 넘기는 방법. 네 번 부르니 server1, server2, server3, server1이 받았어요.
- **최소 연결**(least connections): 지금 맡은 연결이 가장 적은 서버에 넘기는 방법. 연결이 0개인 server3이 받았어요.
- **헬스 체크**(health check): 로드밸런서가 서버마다 살아 있는지 계속 묻는 것. 세 번 잇따라 답하지 않은 server2를 목록에서 뺐어요.
- **L4·L7 로드밸런서**: L4는 주소와 포트만 보고 넘기고 L7은 HTTP 요청을 열어 경로까지 보고 넘겨요.
