# 최소 권한: 동사와 대상을 좁혀서 주기

웹 서버 파드 `web`은 Secret `db-pass` 하나만 읽으면 돼요. 이름을 하나하나 적기 번거로워서 "Secret 목록 보기" 권한을 줬어요. 그런데 그 권한으로 꺼내 보니 같은 곳에 있던 다른 Secret의 값까지 모두 나왔어요.

이 편의 질문은 하나예요. **권한은 왜 꼭 필요한 만큼만 줄까요?** 답을 미리 말하면 넓게 준 읽기 권한은 생각지 못한 것까지 열기 때문이에요. 다른 앱의 Secret이나 다른 계정의 비밀번호 해시가 그래요. 그래서 무엇을 할지(동사)와 어디에 할지(대상)를 일에 필요한 만큼만 좁혀서 줘요.

!!! abstract "이 글에서 알게 되는 것"
    1. 쿠버네티스는 요청마다 누가, 무엇을, 어디에를 허락 목록과 맞춰 봐요(RBAC). 목록에 없는 일은 모두 거절돼요.
    2. Secret을 읽는 동사 `get`, `list`, `watch`는 모두 값까지 돌려줘요. `list` 하나로 그 종류의 값이 모두 열려요.
    3. 그래서 동사와 대상을 일에 꼭 필요한 만큼만 줘요(최소 권한). 데이터베이스도 같아서 "모든 데이터베이스 읽기"는 다른 계정의 비밀번호 해시까지 열어요.

## 1. 목록 보기 권한으로 Secret 값이 모두 나왔어요

사람처럼 파드도 쿠버네티스를 부를 때 쓰는 계정이 있어요. 서비스 계정(ServiceAccount)이라고 해요. `web` 파드는 `web`이라는 서비스 계정으로 쿠버네티스에 요청을 보내요.

같은 곳에는 Secret이 셋 있어요. `db-pass`는 `web`이 쓰는 데이터베이스 비밀번호, `admin-pass`는 관리 화면 비밀번호, `mail-token`은 메일 보내기 서비스의 열쇠예요. 값은 모두 지어냈어요. `web` 계정에 Secret 목록 보기(`list`)를 줬어요.

```yaml
kind: Role
metadata:
  name: web-reader
rules:
  - apiGroups: [""]
    resources: ["secrets"]
    verbs: ["list"]          # Secret 목록 보기
```

이 계정으로 목록을 자세히(`-o yaml`) 꺼내 봤어요. `--as`는 그 계정인 척 요청을 보내 보는 옵션이에요. 출력은 줄였어요.

```
$ kubectl get secrets -o yaml --as=system:serviceaccount:default:web
- metadata: {name: db-pass}
  data: {password: czNjcmV0LWV4YW1wbGU=}
- metadata: {name: admin-pass}
  data: {password: YWRtaW4tZXhhbXBsZQ==}
- metadata: {name: mail-token}
  data: {token: bWFpbC10b2tlbi1leGFtcGxl}
```

이름만 나올 줄 알았는데 값까지 셋 다 나왔어요. Secret 값은 누구나 아는 표로 옮겨 적은 base64라서 명령 한 줄로 원래 값이 돼요([17편](17-secret.md)). 관리 화면 비밀번호와 메일 열쇠까지 `web` 손에 들어온 거예요. 목록만 보라고 준 권한이 왜 값까지 열었을까요? 먼저 쿠버네티스가 요청을 받을 때 무엇을 보는지 볼게요.

## 2. 요청마다 누가, 무엇을, 어디에를 허락 목록과 맞춰 봐요

쿠버네티스에 오는 요청은 모두 API 서버를 거쳐요. API 서버는 쿠버네티스에 무엇을 알리거나 묻는 일을 모두 받는 접수 창구예요. 요청에는 세 가지가 적혀 있어요. 보낸 계정, 하려는 일, 그 일을 할 곳이에요. 하려는 일은 `get`(하나 꺼내기) 같은 동사로 적어요. 할 곳은 Secret이나 파드 같은 물건 종류와 이름으로 적고 이것을 대상이라고 해요.

API 서버는 그 계정에 허락해 둔 목록을 펼쳐 요청과 맞는 줄이 있는지 봐요. 허락 목록은 Role에 적고 그 Role을 어느 계정에 줄지는 RoleBinding으로 이어요.[^rbac] 아래 그림에서 두 요청 카드의 "어디에" 줄을 비교해 보세요.

![가운데 API 서버 상자, 오른쪽 점선으로 이어진 Role 카드 get secrets db-pass. 왼쪽 위 요청 카드 누가 web, 무엇을 get, 어디에 db-pass에서 화살표가 API 서버로 가고 위에 체크와 통과. 왼쪽 아래 빨간 요청 카드 어디에 admin-pass에서 빨간 화살표가 API 서버로 가고 옆에 빨간 가위표와 거절.](img/18/k8s18-check.svg)
**그림 1.** 목록에 있는 `get db-pass`는 통과하고 목록에 없는 `get admin-pass`는 거절돼요.
{ .fig-cap }

목록에는 허락만 적어요. "이건 안 돼요" 같은 금지 줄은 없고 적히지 않은 일은 모두 거절돼요.[^rbac] 이렇게 "누가, 무엇을, 어디에"를 허락 목록으로 적어 두고 요청마다 맞춰 보는 방식을 **RBAC**라고 해요. Role-Based Access Control, 곧 역할로 정하는 접근 허락이라는 뜻이에요.

그렇다면 1절의 목록에는 `list secrets` 한 줄뿐이었는데 왜 값까지 나왔을까요?

## 3. get, list, watch는 모두 값까지 돌려줘요

Secret을 읽는 동사는 셋이에요. `get`은 이름을 대고 하나를 꺼내요. `list`는 그 종류를 한꺼번에 다 꺼내요. `watch`는 지켜보기예요. 처음에 꺼낸 뒤에도 무엇이 바뀔 때마다 바뀐 내용을 계속 보내 줘요. 아래 그림에서 `get`과 `list`가 돌려받는 것을 나란히 보세요.

![위 줄 get db-pass: Secret 상자 셋 가운데 db-pass만 빨갛고 안에 czNjcmV0LWV4YW1wbGU=, admin-pass와 mail-token은 흐리고 값 자리가 비었다. 아래 줄 list: 세 상자가 모두 빨갛고 czNjcmV0LWV4YW1wbGU=, YWRtaW4tZXhhbXBsZQ==, bWFpbC10b2tl…가 보인다.](img/18/k8s18-verbs.svg)
**그림 2.** `get`은 하나를, `list`는 셋 모두를 이름과 값까지 돌려줘요.
{ .fig-cap }

`list`는 이름만 적힌 쪽지를 주지 않아요. 하나하나 `get`으로 꺼낸 것과 같은 내용을 한 번에 몽땅 돌려줘요. `watch`도 같은 내용을 바뀔 때마다 보내요. 누가 비밀번호를 바꾸면 새 비밀번호가 날아와요. 세 동사는 꺼내는 범위만 다르고 돌려주는 내용은 같아요.[^authz] 그래서 Secret에 `list`나 `watch`를 주면 그 종류의 값을 모두 보여 주게 돼요. 공식 문서도 이 점을 따로 경고해요.[^good]

## 4. 동사와 대상을 좁히면 그 하나만 열려요

`web`에 필요한 것은 `db-pass` 하나를 꺼내는 일뿐이에요. 그래서 목록을 바꿔 적어요. 동사는 `get` 하나, 대상은 Secret 가운데 이름이 `db-pass`인 것 하나예요.[^rbac]

```yaml
rules:
  - apiGroups: [""]
    resources: ["secrets"]
    resourceNames: ["db-pass"]   # 이 이름 하나만
    verbs: ["get"]               # 하나 꺼내기만
```

바꾼 뒤에 무엇이 되고 무엇이 안 되는지는 `kubectl auth can-i`로 물어볼 수 있어요.

```
$ kubectl auth can-i get secret/db-pass --as=system:serviceaccount:default:web
yes
$ kubectl auth can-i get secret/admin-pass --as=system:serviceaccount:default:web
no
$ kubectl auth can-i list secrets --as=system:serviceaccount:default:web
no
```

아래 그림은 바꾸기 전과 뒤에 세 Secret이 어떻게 되는지 나란히 놓았어요.

![왼쪽 처음 준 권한 list secrets 아래 Secret 상자 셋 db-pass, admin-pass, mail-token이 모두 빨갛고 값이 보인다. 가운데 화살표. 오른쪽 새로 준 권한 get secrets db-pass 아래 db-pass만 빨갛고 값이 보이며 admin-pass와 mail-token은 회색에 값 자리가 비었고 옆에 가위표.](img/18/k8s18-narrow.svg)
**그림 3.** `list secrets`는 셋을 다 열고 `get db-pass`로 좁히면 하나만 열려요.
{ .fig-cap }

이제 `web` 계정을 누가 훔쳐 가도 열리는 것은 `db-pass` 하나예요. 이렇게 일에 꼭 필요한 동사와 대상만 골라 주는 원칙을 **최소 권한**(least privilege)이라고 해요. 공식 문서도 계정마다 일에 꼭 필요한 권한만 주라고 권해요.[^rbacgood] 쿠버네티스는 요청이 올 때마다 목록을 다시 보니 목록에서 줄을 지우면 이미 준 권한도 그 자리에서 사라져요.

좁혀 줄 때 놓치기 쉬운 곳이 둘 있어요. 하나는 별표(`*`)예요. 동사나 대상 자리의 별표는 "전부"라는 뜻이라서 Secret도 같이 열려요. 나중에 새로 생기는 물건 종류까지 들어오니 공식 문서도 별표를 피하라고 적어요. 다른 하나는 파드를 만드는 권한이에요. 파드를 만들 수 있는 계정은 아무 Secret이나 넣은 파드를 띄워 그 안에서 값을 읽어요. 그래서 파드 만들기도 Secret 읽기만큼 좁혀 줘요.[^rbacgood]

이름을 미리 알 수 없는 일도 있어요. 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램인 컨트롤러([7편](07-reconcile-loop.md))는 맡은 종류를 늘 전부 지켜봐야 해요. 이때만 `list`와 `watch`를 주고 그 컨트롤러가 맡은 종류에만 줘요. 공식 문서도 Secret의 `list`와 `watch`는 꼭 필요한 시스템 부품에만 주라고 해요.[^good]

## 5. 데이터베이스도 넓게 주면 비밀번호 해시까지 열려요

이 원칙은 쿠버네티스에만 있지 않아요. MySQL 같은 데이터베이스 서버도 계정마다 권한을 줘요.

데이터베이스 서버 하나에는 데이터베이스가 여럿 들어 있어요. 앱 데이터를 담은 `app`이 있고 서버가 스스로 쓰는 시스템 데이터베이스 `mysql`도 있어요. `mysql`에는 이 서버에 접속하는 계정 목록과 계정마다 비밀번호 해시가 들어 있어요.[^mysqlgrant] 해시는 값을 넣으면 정해진 값을 내주는 계산이에요. 같은 비밀번호에는 늘 같은 결과가 나오고 결과에서 원래 비밀번호로 되돌릴 수는 없어요.

`app`을 다른 곳으로 옮겨 적는 복제 프로그램에 계정 `repl`을 만들어 주면서 서버 전체 읽기를 줬어요.

```sql
GRANT SELECT ON *.* TO 'repl'@'%';             -- *.* : 서버 안 모든 데이터베이스
SELECT user, authentication_string FROM mysql.user;
-- app   | *9F2C41B7…E1        ← 다른 계정의 비밀번호 해시가 보여요
```

`*.*`는 서버 안 모든 데이터베이스의 모든 표라는 뜻이라 `mysql`까지 열려요.[^mysqlpriv] 해시는 되돌릴 수 없으니 괜찮아 보여요. 그런데 해시를 가져간 사람은 자기 컴퓨터에서 흔한 비밀번호를 하나씩 해시해 같은 결과가 나오는지 맞춰 볼 수 있어요.[^owasp] 맞춰 보는 동안 데이터베이스에는 아무 기록도 남지 않아요. 복제 프로그램은 이 표를 볼 일이 없었는데 권한이 열어 준 거예요.

그래서 `repl`에는 `app` 하나만 열어 줘요.

```sql
GRANT SELECT ON app.* TO 'repl'@'%';           -- app 데이터베이스만
SELECT user, authentication_string FROM mysql.user;
-- ERROR 1142 (42000): SELECT command denied to user 'repl'@'10.1.0.7' for table 'user'
```

아래 그림에서 두 권한이 어디까지 닿는지 보세요.

![왼쪽 빨간 상자 repl: *.* 에서 빨간 화살표 둘이 app 원통과 빨간 mysql 원통으로 가고 mysql 아래 빨간 표 user, 해시, app, *9F2C…. 점선 너머 오른쪽 상자 repl: app.* 에서 화살표가 app 원통으로만 가고 mysql 원통은 회색이며 옆에 가위표.](img/18/k8s18-db.svg)
**그림 4.** `*.*`는 시스템 데이터베이스까지 열어 해시가 보이고 `app.*`로 좁히면 `app`만 열려요.
{ .fig-cap }

MySQL 문서도 시스템 데이터베이스 권한은 보통 계정에 주지 말라고 적어요.[^mysqlpriv] 쿠버네티스에서 `db-pass` 하나만 열어 준 것과 같은 일이에요.

## 정리

쿠버네티스는 요청이 올 때마다 누가, 무엇을, 어디에를 허락 목록과 맞춰 보고 목록에 있는 일만 통과시켜요. 이 방식이 RBAC이에요. 그런데 목록에 한 줄을 넓게 적으면 생각지 못한 것까지 열려요. `get`, `list`, `watch`는 꺼내는 범위만 다르고 돌려주는 내용은 같아서 `list secrets` 한 줄이 다른 앱의 Secret 값까지 열었어요. 데이터베이스에서도 `*.*`로 준 읽기 권한이 다른 계정의 비밀번호 해시까지 열었어요.

그래서 권한은 동사와 대상을 좁혀서 줘요. `web`에는 `get`과 `db-pass` 하나, 복제 계정에는 `app.*` 하나만 줘요. 그러면 계정 하나를 잃어도 열리는 것은 그 하나예요. 이렇게 일에 꼭 필요한 만큼만 주는 원칙이 최소 권한이에요.

다음 편부터는 파드끼리 닿는 길을 봐요. 다른 노드에 뜬 파드에는 어떻게 주소 하나로 닿을까요?

### 새로 나온 말

- **RBAC**(Role-Based Access Control): 누가, 무엇을, 어디에 할지 허락을 목록(Role)으로 적어 두고 요청마다 맞춰 보는 방식. 목록에 없는 `get admin-pass`는 거절됐어요.
- **최소 권한**(least privilege): 일에 꼭 필요한 동사와 대상만 골라 주는 원칙. `web`에는 `get`과 `db-pass` 하나만 줬어요.

[^rbac]: RBAC 문서. Role은 허락만 더하는 목록이고 금지 규칙은 없어요. RoleBinding이 Role을 계정에 이어요. `resourceNames`로 이름을 정해 `get` 같은 요청을 그 하나로 좁힐 수 있어요. <https://kubernetes.io/docs/reference/access-authn-authz/rbac/>
[^authz]: 요청 동사 표와 경고. `get`, `list`, `watch`는 모두 물건의 내용 전체를 돌려줄 수 있어서 돌려받는 데이터로 보면 같아요. `list`를 Secret에 주면 돌려받는 Secret의 값이 드러나요. <https://kubernetes.io/docs/reference/access-authn-authz/authorization/>
[^good]: Secret 다루기 좋은 습관. `list` 권한은 Secret 내용을 가져가게 해 주고 `watch`와 `list`는 가장 높은 권한이 필요한 시스템 부품에만 주라고 해요. <https://kubernetes.io/docs/concepts/security/secrets-good-practices/>
[^rbacgood]: RBAC 좋은 습관. 최소 권한, 별표 권한을 피할 것, 파드를 만드는 권한이 Secret 접근을 함께 준다는 경고가 있어요. <https://kubernetes.io/docs/concepts/security/rbac-good-practices/>
[^mysqlgrant]: MySQL 권한 표. `mysql.user` 표의 `authentication_string` 칸에 계정의 인증 정보(비밀번호 해시)가 들어 있어요. <https://dev.mysql.com/doc/refman/8.0/en/grant-tables.html>
[^mysqlpriv]: MySQL이 주는 권한. 권한은 데이터베이스 하나에 줄 수도 있고 전체(전역, `*.*`)에 줄 수도 있어요. 시스템 데이터베이스 권한은 보통 계정에 주지 말라고 해요. <https://dev.mysql.com/doc/refman/8.0/en/privileges-provided.html>
[^owasp]: OWASP 비밀번호 저장 안내. 해시는 되돌릴 수 없지만 해시를 가진 사람은 후보 비밀번호를 하나씩 해시해서 비교하는 방법으로 맞힐 수 있어요. <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>
