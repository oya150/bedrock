# Secret: 알아볼 수 없게 적혔을 뿐 잠기지는 않은 값

웹 서버 파드 `web`이 데이터베이스에 접속하려면 비밀번호가 있어야 해요. 비밀번호를 이미지나 설정 파일에 그대로 적기는 꺼려져서 쿠버네티스의 Secret에 넣었어요. 다시 꺼내 보니 `czNjcmV0LWV4YW1wbGU=`처럼 알아볼 수 없는 글자로 적혀 있어서 잠긴 것 같아요.

이 편의 질문은 하나예요. **Secret은 왜 암호가 아닐까요?** 답을 미리 말하면 그 글자는 누구나 아는 표로 옮겨 적은 것이라 누구나 열쇠 없이 되돌려요. 비밀번호를 실제로 지키는 것은 저장할 때 잠그는 설정과 누가 읽을 수 있는지 정한 권한이에요.

!!! abstract "이 글에서 알게 되는 것"
    1. Secret의 값은 정해진 표로 옮겨 적은 글자(base64)예요. 열쇠가 없어서 명령 한 줄로 누구나 되돌려요.
    2. 기본 설정에서 쿠버네티스는 Secret을 저장소에 원래 값 그대로 적어요. 저장할 때 암호화하도록 켜야 저장소 파일이나 백업을 가져간 사람이 못 읽어요.
    3. 읽을 권한이 있는 요청에게는 쿠버네티스가 언제든 원래 값을 내줘요. 그래서 값을 지키는 마지막 문은 누가 읽을 수 있느냐예요.

## 1. Secret에 넣은 값은 명령 한 줄로 다시 나와요

비밀번호는 `s3cret-example`이라고 지어 둘게요. 이 값을 `db-pass`라는 Secret에 넣어요. **Secret**은 비밀번호나 열쇠처럼 남이 알면 안 되는 값을 담아 두는 쿠버네티스 물건이에요. 원하는 상태를 적은 문서인 매니페스트([7편](07-reconcile-loop.md))로 이렇게 적어 보내요.

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: db-pass
stringData:
  password: s3cret-example   # 원래 글자로 적어 보내요
```

보낸 Secret을 다시 꺼내 봐요. `kubectl`은 쿠버네티스에 명령을 보내는 프로그램이에요. 출력은 줄였어요.

```
$ kubectl get secret db-pass -o yaml
data:
  password: czNjcmV0LWV4YW1wbGU=
kind: Secret
```

`password`에 `s3cret-example` 대신 `czNjcmV0LWV4YW1wbGU=`가 적혀 있어요. 여기에 `base64 -d`라는 명령 한 줄을 붙이면 이렇게 돼요.

```
$ kubectl get secret db-pass -o jsonpath='{.data.password}' | base64 -d
s3cret-example
```

열쇠 하나 넣지 않았는데 원래 값이 나왔어요. 저 글자는 어떻게 만들어졌을까요?

## 2. base64는 정해진 표로 옮겨 적은 것이에요

`s3cret-example`의 앞 세 글자 `s`, `3`, `c`로 따라가 볼게요.

컴퓨터는 글자마다 번호를 정해 두고 그 번호를 0과 1로 저장해요([컴퓨터 3편](../computer/03-how-computers-keep-letters.md)). 영어 글자와 숫자는 한 글자가 0과 1 여덟 자리예요. 그래서 세 글자는 스물네 자리예요. 이 스물네 자리를 이번에는 여섯 자리씩 끊어 네 토막을 만들어요. 토막마다 0과 1을 숫자로 읽고 64가지 글자를 늘어놓은 표에서 그 번호의 글자를 찾아요. 아래 그림을 위에서 아래로 따라가 보세요.

![맨 위 글자 s, 3, c. 그 아래 글자마다 여덟 자리 01110011, 00110011, 01100011과 옆에 8자리씩. 그 아래 같은 자리를 여섯 자리씩 끊은 011100, 110011, 001101, 100011과 옆에 6자리씩. 그 아래 숫자 28, 51, 13, 35. 빨간 화살표가 내려가 빨간 글자 c, z, N, j. 맨 아래 작은 표 A~Z는 0~25, a~z는 26~51, 0~9는 52~61, + / 는 62, 63.](img/17/k8s17-b64.svg)
**그림 1.** `s3c`의 스물네 자리를 여섯 자리씩 끊으면 28, 51, 13, 35가 되고 표에서 `c`, `z`, `N`, `j`가 돼요.
{ .fig-cap }

그래서 `s3c`는 `czNj`가 돼요. 나머지 글자도 세 글자씩 같은 일을 하면 `s3cret-example` 전체가 `czNjcmV0LWV4YW1wbGU=`가 돼요. 이렇게 데이터를 여섯 자리씩 끊어 64가지 글자로 옮겨 적는 방법을 **base64**라고 해요. 원래 글자 수가 셋으로 나누어떨어지지 않으면 끝에 `=`를 붙여 모자란 자리를 채워요. `s3cret-example`은 열네 글자라 하나가 남아서 끝에 `=`가 붙었어요.

파이썬으로도 똑같이 나와요.

```python
import base64
print(base64.b64encode(b"s3cret-example"))          # b'czNjcmV0LWV4YW1wbGU='
print(base64.b64decode("czNjcmV0LWV4YW1wbGU="))     # b's3cret-example'
```

되돌리기는 거꾸로 하면 돼요. `c`를 표에서 찾으면 28이고 28은 `011100`이에요. 이렇게 거꾸로 따라가면 `s`, `3`, `c`가 나와요. 1절의 `base64 -d`가 한 일이 이거예요.

## 3. 열쇠가 없으니 누구나 되돌려요

암호와 비교해 볼게요. 암호는 글자를 정해 둔 만큼 밀어 써서 남이 못 읽게 바꾼 글이에요. "바다 가자"를 한 글자씩 밀면 "사라 나차"가 돼요. 몇 글자 밀었는지는 주고받는 두 사람만 알아요. 이 비밀 숫자를 열쇠라고 해요([컴퓨터 10편](../computer/10-how-to-keep-messages-secret.md)). 아래 그림에서 두 줄의 화살표 위 낱말을 보세요.

![위 줄 암호: 바다 가자가 열쇠 1 화살표를 지나 사라 나차가 되고 그다음 열쇠 없으면 가위표. 아래 빨간 줄 base64: s3c가 빨간 열쇠 없음 화살표를 지나 czNj가 되고 그다음 빨간 칸 누구나 되돌림 s3c.](img/17/k8s17-compare.svg)
**그림 2.** 암호는 열쇠를 알아야 되돌리고 base64는 열쇠가 없어서 누구나 되돌려요.
{ .fig-cap }

base64에는 열쇠가 없어요. 표가 하나뿐이고 세상 모두가 같은 표를 써요. 그래서 공식 문서도 base64는 암호화 방법이 못 되고 원래 글자로 적어 둔 것보다 더 지켜 주는 게 없다고 적어요.[^good]

숨겨 주지도 못하는데 쿠버네티스는 왜 base64를 쓸까요? Secret에는 비밀번호 같은 글자만 담지 않아요. 인증서나 열쇠 파일처럼 0과 1이 아무렇게나 늘어선 데이터도 담아요. 그런데 쿠버네티스에 주고받는 문서는 글자로 쓰는 YAML이나 JSON이에요. 그래서 어떤 데이터든 글자로 적어 보내려고 base64로 옮겨요.[^secret] 숨기려는 목적은 처음부터 없었어요.

## 4. 기본 설정에서는 etcd에 원래 값 그대로 남아요

그럼 Secret은 쿠버네티스 안 어디에 놓일까요? `kubectl`이 보낸 요청은 늘 API 서버로 가요. API 서버는 쿠버네티스에 무엇을 알리거나 묻는 일을 모두 받는 접수 창구예요. API 서버는 받은 것을 etcd에 적어요. etcd는 쿠버네티스의 모든 상태를 적어 두는 저장소예요([29편](29-api-server-etcd.md)).[^etcd]

기본 설정에서 API 서버는 Secret을 etcd에 암호화하지 않고 적어요.[^secret] etcd의 내용은 디스크에 파일로 남고 고장에 대비해 백업도 떠 둬요. 그 디스크나 백업 파일을 손에 넣은 사람은 API 서버를 거치지 않고 `s3cret-example`을 읽어요. 아래 그림 위 줄의 빨간 글자를 보세요.

![두 줄. 위 줄 기본 설정: API 서버 상자에서 화살표가 etcd 원통으로 가고 원통 안에 빨간 s3cret-example, 다시 화살표가 빨간 테두리 백업 파일 상자로 가고 그 안에도 빨간 s3cret-example. 아래 줄 저장 시 암호화: API 서버 상자 아래 빨간 열쇠 key1, 화살표가 etcd 원통으로 가고 원통 안과 백업 파일 상자 안에 회색 k8s:enc: 뒤에 알아볼 수 없는 바이트.](img/17/k8s17-store.svg)
**그림 3.** 기본 설정에서는 etcd와 백업에 원래 값이 남고 저장 시 암호화를 켜면 알아볼 수 없는 바이트만 남아요.
{ .fig-cap }

이 길을 막으려면 etcd에 쓸 때 잠가야 해요. 어떤 물건을 어떤 방식과 열쇠로 잠글지 적은 설정 파일을 만들어 API 서버를 띄울 때 넘겨요(`--encryption-provider-config`).[^encrypt]

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources: ["secrets"]          # Secret만 잠가요
    providers:
      - secretbox:                  # 이 방식과 열쇠로 잠가요
          keys:
            - name: key1
              secret: <base64로 적은 32바이트 열쇠>
      - identity: {}                # 잠그기 전에 적힌 것도 읽을 수 있게 둬요
```

이제 API 서버는 Secret을 etcd에 쓰기 직전에 열쇠로 암호화하고 읽을 때는 열쇠로 풀어요. etcd에서 직접 꺼내 보면 `k8s:enc:secretbox:v1:key1:`로 시작하는 알아볼 수 없는 바이트만 나와요. 이렇게 저장소에 쓸 때 암호화하는 것을 **저장 시 암호화**(encryption at rest)라고 해요. base64와 달리 여기에는 진짜 열쇠가 있어요.

저장 시 암호화는 기본으로 꺼져 있어서 클러스터를 관리하는 사람이 켜야 해요. 켠 뒤에도 할 일이 하나 남아요. 이미 etcd에 있던 Secret은 다시 쓰일 때까지 잠기지 않은 채로 있어요. 그래서 켜고 나면 있던 Secret을 모두 한 번씩 다시 써요.[^encrypt]

```
$ kubectl get secrets --all-namespaces -o json | kubectl replace -f -
```

## 5. 읽을 권한이 있으면 API 서버가 풀어서 내줘요

저장 시 암호화로 etcd를 통째로 가져가는 길은 막았어요. 그런데 열쇠는 API 서버가 쥐고 있어요. API 서버는 누구에게 풀어 줄까요? 아래 그림에서 두 요청이 무엇을 돌려받는지 보세요.

![가운데 세로로 긴 API 서버 상자 안 아래에 빨간 열쇠 key1. 위에 etcd 원통이 양쪽 화살표로 이어지고 원통 안은 회색 k8s:enc:…. 왼쪽 위 읽기 권한 있음 상자에서 화살표가 API 서버로 가고 오른쪽으로 빨간 화살표가 나와 빨간 칸 czNjcmV0LWV4YW1wbGU=, 다시 빨간 화살표 base64 -d를 지나 빨간 칸 s3cret-example. 왼쪽 아래 읽기 권한 없음 상자에서 화살표가 API 서버로 가고 오른쪽으로 회색 화살표와 가위표, 회색 칸 Forbidden.](img/17/k8s17-read.svg)
**그림 4.** 읽기 권한이 있는 요청은 원래 값을 받고 권한이 없는 요청은 거절돼요.
{ .fig-cap }

API 서버는 Secret을 읽을 권한이 있는 요청에게 열쇠로 풀어서 내줘요. 내줄 때 다시 base64로 옮겨 적지만 1절처럼 명령 한 줄이면 원래 값이 나와요. 권한이 없는 요청은 이렇게 거절돼요.

```
$ kubectl get secret db-pass
Error from server (Forbidden): secrets "db-pass" is forbidden: User "dev" cannot get resource "secrets" ...
```

저장 시 암호화는 etcd를 가져간 사람만 막고 권한을 가진 요청 앞에서는 아무 일도 하지 않아요. 그러니 Secret을 읽을 권한이 곧 값을 볼 권한이에요.[^secret]

파드 안에서도 마찬가지예요. `web` 컨테이너는 Secret을 환경 변수(프로그램이 시작할 때 받는 "이름=값" 쪽지)나 파일로 받아요. 어느 길이든 컨테이너 안에는 base64를 푼 `s3cret-example`이 들어가요.

```yaml
env:
  - name: DB_PASSWORD
    valueFrom:
      secretKeyRef: {name: db-pass, key: password}   # 컨테이너 안에서는 s3cret-example
```

그래서 앱이 이 값을 로그(프로그램이 남기는 기록)에 찍으면 로그를 읽는 사람도 비밀번호를 봐요. 공식 문서도 받은 비밀값을 로그에 남기지 말라고 적어요.[^good] 권한은 생각보다 넓게 새기도 해요. 파드를 만들 수 있는 사람은 아무 Secret이나 넣은 파드를 띄워 그 안에서 값을 읽어요.[^secret]

비밀번호를 보통 설정 묶음(ConfigMap, [24편](24-configmap.md))과 따로 Secret에 두는 까닭도 여기 있어요. 둘 다 기본으로는 원래 값 그대로 저장돼요. 그래도 Secret으로 따로 두어야 저장 시 암호화를 Secret에만 켜고 읽을 권한도 Secret에만 좁힐 수 있어요.

## 정리

Secret에 넣은 `s3cret-example`은 `czNjcmV0LWV4YW1wbGU=`로 보여요. 세 글자씩 묶어 여섯 자리씩 끊고 누구나 아는 표에서 글자를 찾은 base64예요. 열쇠가 없으니 같은 표로 누구나 되돌리고 그래서 암호가 못 돼요.

실제 보호는 두 곳에서 와요. 저장 시 암호화를 켜면 API 서버가 열쇠로 잠가서 etcd에 적으니 etcd 파일이나 백업을 가져가도 못 읽어요. 그래도 읽을 권한이 있는 요청에게는 API 서버가 풀어서 내줘요. 그래서 비밀번호를 지키는 마지막 문은 누가 읽을 수 있느냐예요.

다음 편에서는 그 권한을 어떻게 주는지 보며 이걸 물어요. 권한은 왜 꼭 필요한 만큼만 줄까요?

### 새로 나온 말

- **Secret**: 비밀번호처럼 남이 알면 안 되는 값을 담는 쿠버네티스 물건. `db-pass`에 `s3cret-example`을 담았어요.
- **base64**: 데이터를 여섯 자리씩 끊어 64가지 글자로 옮겨 적는 방법. 열쇠가 없어서 누구나 되돌려요. `s3c`는 `czNj`가 돼요.
- **저장 시 암호화**(encryption at rest): API 서버가 etcd에 쓸 때 열쇠로 잠가서 저장하는 일. 기본은 꺼져 있어서 `EncryptionConfiguration`으로 켜야 해요.

[^secret]: Secret의 `data` 값은 base64로 적어요. 기본 설정에서 Secret은 etcd에 암호화 없이 저장돼요. API를 쓸 수 있는 사람과 etcd에 닿는 사람은 Secret을 꺼내 보거나 고칠 수 있어요. 파드를 만들 수 있는 사람도 같은 쿠버네티스 네임스페이스(파드를 묶어 두는 구역)의 Secret을 읽을 수 있어요. <https://kubernetes.io/docs/concepts/configuration/secret/>
[^good]: Secret 다루기 좋은 습관. base64는 암호화 방법이 못 된다는 경고와 받은 비밀값을 로그에 남기지 말라는 안내가 있어요. <https://kubernetes.io/docs/concepts/security/secrets-good-practices/>
[^encrypt]: 저장 시 암호화 설정. 기본은 꺼져 있어요. kube-apiserver에 `--encryption-provider-config`로 `EncryptionConfiguration` 파일을 넘겨 켜요. 이미 있던 값은 다시 쓰일 때까지 잠기지 않아서 모두 다시 쓰는 명령을 안내해요. 열쇠를 바깥 열쇠 관리 서비스에 맡기는 KMS 방식도 있어요. <https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/>
[^etcd]: 쿠버네티스 구성 요소. etcd는 클러스터의 모든 데이터를 담는 저장소예요. <https://kubernetes.io/docs/concepts/overview/components/>
