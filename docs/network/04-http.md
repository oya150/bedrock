# HTTP: 요청과 응답

브라우저 주소창에 주소를 치면 페이지가 뜨고 가끔은 "404 Not Found"가 떠요. 그 사이에 브라우저와 서버는 TCP 연결 위로 바이트를 주고받아요([2편](02-tcp.md)). 그런데 TCP는 바이트를 빠짐없이 나를 뿐 거기에 무엇을 적을지는 정하지 않아요.

이 편의 질문은 하나예요. **브라우저와 서버는 정확히 무엇을 주고받을까요?** 답을 미리 말하면 정해진 꼴로 적은 글을 주고받아요. 부탁하는 글에는 할 일과 대상을, 답하는 글에는 결과 번호와 내용을 적어요.

!!! abstract "이 글에서 알게 되는 것"
    1. 브라우저는 무엇을(메서드) 어디에(경로) 해 달라는지 적은 글(HTTP 요청)을 보내요. 서버는 결과 번호와 내용을 담은 글(HTTP 응답)로 답해요.
    2. 읽어 올 때는 GET, 무언가 보낼 때는 POST를 쓰고 보낼 내용은 본문에 담아요. 결과 번호(상태 코드)의 첫 자리로 성공인지, 어느 쪽 잘못인지 알아요.
    3. 서버는 요청을 하나씩 따로 봐요. 앞 요청과 이으려면 서버가 준 값(쿠키)을 브라우저가 요청마다 실어 보내요.

## 1. 요청은 메서드와 경로를 적은 글이에요

주고받는 글을 눈으로 보려고 메모를 저장해 두는 작은 서버를 `localhost`의 18014번 포트에 띄웠어요(코드는 이 절 끝의 접힌 상자에 있어요). 1번 메모에는 `hello`가 들어 있어요. 요청은 `curl`로 보내요. `curl`은 터미널에서 요청을 보내는 프로그램이고 `-v`를 붙이면 주고받은 글을 보여 줘요.

```
curl -v http://localhost:18014/notes/1
```

`>`로 시작하는 줄이 `curl`이 보낸 글이에요.

```
> GET /notes/1 HTTP/1.1
> Host: localhost:18014
> User-Agent: curl/8.7.1
> Accept: */*
>
```

사람이 읽을 수 있는 글이에요. 아래 그림에서 첫 줄의 빨간 두 조각을 보세요.

![요청 한 장. 첫 줄은 빨간 GET, 빨간 /notes/1, HTTP/1.1 세 조각이고 위에 메서드, 경로, 판. 그 아래 Host: localhost:18014, Accept: */* 두 줄, 점선 빈 줄, GET은 본문 없음. 오른쪽에 요청 줄, 헤더, 빈 줄 묶음 표시.](img/04/n04-request.svg)
**그림 1.** 요청 첫 줄에 할 일 `GET`과 대상 `/notes/1`이 적혀 있어요.
{ .fig-cap }

첫 줄은 요청 줄이에요. 맨 앞의 메서드 `GET`은 무엇을 해 달라는지 적어요. `GET`은 "가져다주세요"예요. 다음의 경로 `/notes/1`은 서버 안에서 무엇을 원하는지 적어요. 주소 `http://localhost:18014/notes/1`에서 포트 다음 부분이에요. 끝의 `HTTP/1.1`은 어느 판의 약속으로 말하는지 적어요.

그 아래 줄들은 헤더예요. 한 줄에 `이름: 값`을 하나씩 적어요. `Host`는 어느 이름으로 찾아왔는지 알려 줘요. 서버 한 대가 이름이 다른 사이트 여러 개를 맡기도 해서 이 줄이 있어야 해요. 마지막 빈 줄은 "요청 글은 여기까지"라는 표시예요.

이렇게 메서드·경로·헤더·본문을 정해진 꼴로 적은 부탁을 **HTTP 요청**이라고 해요. HTTP는 HyperText Transfer Protocol의 줄임말로 이 글의 꼴을 정한 약속이에요. 브라우저가 페이지를 열 때도 같은 꼴로 보내요. 주소에 포트를 적지 않으면 `http`는 80번으로 가요([1편](01-ports.md)).

??? note "직접 해 보기: 메모 서버 띄우기"
    ```python
    import json, secrets
    from http.server import BaseHTTPRequestHandler, HTTPServer

    notes = {1: "hello"}        # 메모 번호 → 내용
    sessions = {}               # 세션 값 → 사용자 이름

    class App(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def reply(self, code, body, cookie=None):
            data = json.dumps(body).encode()
            self.send_response(code)                          # 상태 줄
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            if cookie:
                self.send_header("Set-Cookie", f"session={cookie}")
            self.end_headers()                                # 빈 줄
            self.wfile.write(data)                            # 본문

        def do_GET(self):
            if self.path == "/me":
                token = self.headers.get("Cookie", "").removeprefix("session=")
                if token in sessions:
                    return self.reply(200, {"user": sessions[token]})
                return self.reply(401, {"error": "who are you?"})
            note_id = int(self.path.split("/")[-1])           # /notes/1 → 1
            if note_id in notes:
                return self.reply(200, {"id": note_id, "text": notes[note_id]})
            self.reply(404, {"error": "no such note"})

        def do_POST(self):
            size = int(self.headers["Content-Length"])
            body = json.loads(self.rfile.read(size))          # 본문을 읽어요
            if self.path == "/login":
                token = secrets.token_hex(8)                  # 짐작하기 어려운 값
                sessions[token] = body["user"]
                return self.reply(200, {"user": body["user"]}, cookie=token)
            if "text" not in body:
                return self.reply(400, {"error": "text is required"})
            notes[len(notes) + 1] = body["text"]
            self.reply(201, {"id": len(notes)})

    HTTPServer(("127.0.0.1", 18014), App).serve_forever()
    ```

    이 코드를 터미널 하나에서 돌려 두고 다른 터미널에서 본문의 `curl`을 차례로 보내면 같은 글이 찍혀요. 세션 값은 돌릴 때마다 달라요. 다 보면 `Ctrl+C`로 멈춰요.

## 2. 응답은 상태 코드와 본문을 담아요

같은 `curl -v` 출력에서 `<`로 시작하는 줄이 서버가 돌려준 글이에요. 맨 아래 줄은 본문이에요.

```
< HTTP/1.1 200 OK
< Server: BaseHTTP/0.6 Python/3.12.7
< Date: …
< Content-Type: application/json
< Content-Length: 26
<
{"id": 1, "text": "hello"}
```

아래 그림에서 첫 줄의 빨간 조각을 보세요. `Server`와 `Date` 줄은 그림에서 뺐어요.

![응답 한 장. 첫 줄은 HTTP/1.1, 빨간 200, OK 세 조각이고 위에 판, 빨간 상태 코드, 짧은 말. 그 아래 Content-Type: application/json, Content-Length: 26, 점선 빈 줄, {"id": 1, "text": "hello"}. 오른쪽에 상태 줄, 헤더, 빈 줄, 본문 묶음 표시.](img/04/n04-response.svg)
**그림 2.** 응답 첫 줄의 `200`이 요청대로 됐다고 알리고 빈 줄 아래에 1번 메모가 와요.
{ .fig-cap }

첫 줄은 상태 줄이에요. 판 다음의 `200`이 결과 번호이고 `OK`는 사람이 읽으라고 붙인 짧은 말이에요. 그 아래는 요청처럼 헤더예요. `Content-Type: application/json`은 본문이 JSON(이름과 값을 중괄호 안에 쌍점으로 이어 적는 글 꼴)이라는 뜻이에요. 브라우저가 페이지를 받을 때는 여기에 `text/html`이 오고 본문에 페이지 내용이 와요.

`Content-Length: 26`은 본문이 26바이트라는 뜻이에요. TCP는 바이트를 이어서 나를 뿐 어디서 끊으라고 알려 주지 않아요([2편](02-tcp.md)). 그래서 받는 쪽은 빈 줄 다음부터 이 숫자만큼 읽고 본문이 끝났다고 알아요.

이렇게 상태 코드·헤더·본문을 담은 답을 **HTTP 응답**이라고 해요.

## 3. 보낼 것이 있으면 POST로 본문에 담아요

이번에는 메모를 새로 남겨요. 가져올 것은 없고 건넬 것이 있으니 메서드를 바꿔요.

```
curl -v -H 'Content-Type: application/json' -d '{"text": "buy milk"}' http://localhost:18014/notes
```

`-d`로 본문을 주면 `curl`이 메서드를 `POST`로 바꿔요. `-H`는 헤더 한 줄을 더해요. `curl -v`는 본문을 `[20 bytes data]`로 줄여 보여 줘서 여기서는 오간 글을 그대로 옮겼어요.

```
POST /notes HTTP/1.1
Host: localhost:18014
Content-Type: application/json
Content-Length: 20

{"text": "buy milk"}
```

```
HTTP/1.1 201 Created
Content-Type: application/json
Content-Length: 9

{"id": 2}
```

`POST`는 "이걸 받아서 처리해 주세요"예요. 건넬 내용은 요청에도 빈 줄 다음 본문에 실어요. 서버는 메모를 2번으로 저장하고 `201 Created`(새로 만들었어요)로 답했어요. 이제 `curl http://localhost:18014/notes/2`를 보내면 `{"id": 2, "text": "buy milk"}`가 와요.

둘을 가르는 까닭이 있어요. `GET`은 읽기만 해서 몇 번을 보내도 서버의 데이터가 그대로예요. `POST`는 서버에 무언가를 남겨서 같은 요청을 두 번 보내면 메모도 두 개 생겨요. 브라우저가 `POST`로 보낸 페이지를 새로 고칠 때 "다시 보낼까요?"라고 묻는 것도 이 때문이에요. 고칠 때 쓰는 `PUT`, 지울 때 쓰는 `DELETE` 같은 메서드도 있어요.

## 4. 상태 코드 첫 자리로 어느 쪽 잘못인지 알아요

지금까지는 200과 201이 왔어요. 이번에는 일부러 잘못 보내요. `-i`는 응답의 상태 줄과 헤더를 본문과 함께 보여 줘요.

```
curl -i http://localhost:18014/notes/9
curl -i -H 'Content-Type: application/json' -d '{}' http://localhost:18014/notes
```

```
HTTP/1.1 404 Not Found      {"error": "no such note"}
HTTP/1.1 400 Bad Request    {"error": "text is required"}
```

9번 메모는 없어서 `404`, 메모 내용 없이 보내서 `400`이 왔어요. 요청 꼴은 맞는데 내용이 틀려서 서버가 다른 번호로 답했어요. 이 세 자리 수를 **상태 코드**라고 해요. 아래 표에서 빨간 첫 자리를 보세요.

![표. 열은 첫 자리, 뜻, 예. 빨간 2 성공 200 201, 빨간 3 다른 주소로 301, 빨간 4 요청 쪽 잘못 400 401 404, 빨간 5 서버 쪽 잘못 500.](img/04/n04-status.svg)
**그림 3.** 상태 코드는 첫 자리가 2면 성공, 3이면 다른 주소로, 4면 요청 쪽 잘못, 5면 서버 쪽 잘못이에요.
{ .fig-cap }

3으로 시작하면 `Location` 헤더에 적힌 다른 주소로 가 보라는 뜻이에요. 4와 5는 고칠 곳이 달라요. 4로 시작하면 요청을 고쳐야 해요. 경로를 잘못 적었거나 본문이 빠졌을 수 있어요. 5로 시작하면 요청은 괜찮은데 서버가 처리하다 탈이 난 거예요. 예를 들어 서버 코드에서 예외가 나면 `500`이 와요. 이때는 같은 요청을 고쳐 보내도 소용없고 서버를 봐야 해요.

## 5. 서버는 요청을 따로 봐서 쿠키로 이어요

메모 서버에는 "내가 누구인지" 알려 주는 `/me`가 있어요. 그냥 물으면 이렇게 와요.

```
curl -i http://localhost:18014/me
```

```
HTTP/1.1 401 Unauthorized   {"error": "who are you?"}
```

서버가 누군지 모르는 까닭은 요청 글 어디에도 보낸 사람이 적혀 있지 않아서예요. 서버는 요청 하나를 받아 답하면 그걸로 끝이고 다음 요청과 이어서 기억하지 않아요. 로그인을 해도 그다음 요청은 처음 보는 요청이에요.

그래서 로그인 상태를 이으려면 서버가 값을 하나 쥐여 줘요. 로그인 요청에 서버는 이렇게 답해요.

```
curl -i -c jar.txt -H 'Content-Type: application/json' -d '{"user": "kim"}' http://localhost:18014/login
```

```
HTTP/1.1 200 OK
Set-Cookie: session=c397330bdef3f19c
```

`Set-Cookie`는 "다음부터 이 값을 실어 보내세요"라는 헤더예요. `curl`은 `-c`로 이 값을 `jar.txt`에 적어 두고 `-b`로 다음 요청에 `Cookie: session=c397330bdef3f19c` 헤더를 붙여요. 브라우저는 이 일을 알아서 해요. 같은 사이트로 보내는 요청마다 이 값을 실어요.

```
curl -i -b jar.txt http://localhost:18014/me
```

```
HTTP/1.1 200 OK             {"user": "kim"}
```

이번에는 서버가 `kim`을 알아봤어요. 아래 그림에서 왼쪽과 오른쪽의 빨간 두 줄을 비교해 보세요.

![두 쪽. 왼쪽 쿠키 없이: 브라우저에서 서버로 GET /me, 서버에서 브라우저로 401 Unauthorized. 오른쪽 쿠키를 실으면: POST /login, 200 OK와 빨간 Set-Cookie: session=c397…, GET /me와 빨간 Cookie: session=c397…, 200 OK와 {"user": "kim"}.](img/04/n04-cookie.svg)
**그림 4.** 서버가 준 값을 다음 요청에 실어 보내자 서버가 같은 사용자인 걸 알아봤어요.
{ .fig-cap }

이렇게 서버가 준 값을 브라우저가 다음 요청마다 실어 보내는 것을 **쿠키**(cookie)라고 해요. 서버는 값과 사용자를 짝지은 표(코드의 `sessions`)에서 `c397…`을 찾아 `kim`을 꺼냈어요. 요청은 여전히 하나하나 따로예요. 다만 요청마다 같은 값이 붙어서 서버가 이어 볼 수 있어요. 그 값은 남이 짐작해 흉내 내지 못하게 길고 아무렇게나 섞인 값으로 만들어요.

## 정리

브라우저와 서버는 TCP 연결 위로 정해진 꼴의 글을 주고받아요. 요청은 메서드와 경로를 적은 첫 줄, 헤더, 빈 줄, 본문으로 되어 있어요. 읽어 올 때는 `GET`을 쓰고 건넬 것이 있으면 `POST`로 본문에 담아요. 응답은 상태 코드를 적은 첫 줄, 헤더, 빈 줄, 본문이에요. 상태 코드 첫 자리가 2면 성공, 4면 요청 쪽 잘못, 5면 서버 쪽 잘못이에요. 서버는 요청을 하나씩 따로 보기 때문에 로그인 상태처럼 이어져야 하는 것은 쿠키를 주고받아 이어요.

이 편으로 네트워크 갈래를 닫아요. [1편](01-ports.md)에서 포트 번호가 한 컴퓨터 안의 어느 프로그램이 받을지 정했어요. [2편](02-tcp.md)의 TCP는 번호와 재전송으로 패킷을 빠짐없이 차례대로 전했고 [3편](03-udp.md)의 UDP는 연결 없이 바로 보냈어요. 이 편의 HTTP는 그 위에 무엇을 적을지 정했어요.

그런데 요청과 응답은 사람이 읽을 수 있는 글이었어요. 오가는 길의 다른 컴퓨터도 메모와 쿠키를 읽을 수 있다는 뜻이에요. [서버 네트워크](../server-network/index.md) 갈래에서는 이 글을 남이 읽거나 고치지 못하게 하는 방법부터 실제 서버를 바깥과 잇는 방법까지 봐요.

### 새로 나온 말

- **HTTP 요청**, **HTTP 응답**: 메서드·경로·헤더·본문을 정해진 꼴로 적은 부탁 / 상태 코드·헤더·본문을 담은 답. `GET /notes/1 HTTP/1.1`을 보내자 `HTTP/1.1 200 OK`와 1번 메모가 왔어요.
- **상태 코드**: 응답이 어떻게 됐는지 알리는 세 자리 수. 첫 자리 2는 성공, 4는 요청 쪽 잘못, 5는 서버 쪽 잘못. 없는 9번 메모를 달라고 하자 `404`가 왔어요.
- **쿠키**(cookie): 서버가 준 값을 브라우저가 다음 요청마다 실어 보내는 것. `Set-Cookie: session=…`로 받은 값을 실어 보내자 `/me`가 `kim`을 알아봤어요.
