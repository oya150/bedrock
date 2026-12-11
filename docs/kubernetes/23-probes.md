# 프로브: 살아 있음과 준비됨을 따로 묻기

웹 서버 파드 셋이 Service 하나를 앞에 두고 요청을 나눠 받아요. 어느 날부터 요청 셋에 하나꼴로 답이 오지 않아요. 그런데 파드 목록을 보면 셋 모두 `Running`이고 다시 시작한 적도 없어요.

이 편의 질문은 하나예요. **프로세스는 떠 있는데 요청에 답하지 못하는 컨테이너를 쿠버네티스는 어떻게 알아채고 어떻게 다룰까요?** 답을 미리 말하면 노드의 kubelet이 정해 둔 간격마다 컨테이너에게 괜찮은지 물어요. 살아 있는지 묻는 질문에 잇따라 실패하면 다시 시작하고 요청을 받을 준비가 됐는지 묻는 질문에 실패하면 주소 목록에서만 빼요.

!!! abstract "이 글에서 알게 되는 것"
    1. 쿠버네티스는 원래 프로세스가 떠 있는지만 봐요. 멈춘 프로그램을 알아채려면 프로그램에게 따로 물어야 해요(프로브).
    2. 살아 있는지 묻는 liveness 프로브가 잇따라 실패하면 컨테이너를 다시 시작하고 준비됐는지 묻는 readiness 프로브가 실패하면 Service 주소 목록에서만 빼요.
    3. 늦게 뜨는 프로그램은 다 뜰 때까지 기다려 주는 startup 프로브를 둬요. liveness 프로브에는 다시 시작해서 고쳐지는 자기 상태만 넣어요.

## 1. 쿠버네티스는 프로세스가 떠 있는지만 봐요

예시는 Deployment `web`이 띄운 웹 서버 파드 `web-1`, `web-2`, `web-3`이에요. 셋 앞에는 Service `web`이 서서 요청을 하나씩 나눠 줘요. Service는 바뀌지 않는 주소를 주고 준비된 파드의 주소 목록을 들고 요청을 넘기는 대표 주소예요([9편](09-service.md)).

`web-2` 안에서는 스레드 둘이 서로가 쥔 락을 기다리며 영영 멈췄어요. 이런 상태를 교착 상태라고 해요([동시성 3편](../concurrency/03-deadlock.md)). 프로세스(실행 중인 프로그램, [운영체제 1편](../os/01-process.md))는 살아 있지만 들어온 요청에 아무 답도 하지 않아요. 아래 그림에서 `web-2`로 가는 요청을 보세요.

![왼쪽 Service web에서 화살표 셋이 오른쪽 web-1, web-2, web-3으로 간다. web-2로 가는 화살표에 빨간 ✗. web-2 상자는 빨갛고 멈춤, 나머지는 답함. 세 파드 옆에 모두 Running, web-2 옆 글씨만 빨갛다.](img/23/k8s23-open.svg)
**그림 1.** `web-2`는 멈춰서 답하지 않는데 상태는 셋 다 `Running`이에요.
{ .fig-cap }

파드 목록은 이래요. 이름은 짧게 줄여 적었어요.

```text
$ kubectl get pods
NAME    READY   STATUS    RESTARTS   AGE
web-1   1/1     Running   0          3h
web-2   1/1     Running   0          3h
web-3   1/1     Running   0          3h
```

노드마다 kubelet이라는 프로그램이 떠서 그 노드의 파드를 띄우고 돌봐요. kubelet은 컨테이너의 프로세스가 끝나면 알아채고 다시 띄워요. 그런데 `web-2`의 프로세스는 끝나지 않고 멈췄어요. 떠 있으니 kubelet 눈에는 멀쩡해요. 프로그램 속사정은 프로그램에게 물어봐야 알아요.

## 2. liveness 프로브가 잇따라 실패하면 컨테이너를 다시 시작해요

웹 서버가 `/healthz`라는 주소를 하나 열어 둬요. 여기로 요청이 오면 자기 상태를 보고 괜찮으면 200으로 답해요. 200은 "잘 처리했다"는 HTTP 상태 코드예요([네트워크 4편](../network/04-http.md)). 멈춘 프로그램은 답을 못 하니 kubelet은 기다리다 실패로 쳐요. 파드의 매니페스트(원하는 상태를 적은 문서)에서 컨테이너 칸에 이렇게 적어요([7편](07-reconcile-loop.md)).

```yaml
livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
  periodSeconds: 10      # 10초마다 묻고
  failureThreshold: 3    # 잇따라 세 번 실패하면 문제로 봐요
```

kubelet이 정해 둔 간격마다 컨테이너에게 괜찮은지 묻는 일을 **프로브**(probe)라고 해요.[^probe] 웹 주소로 물을 때는 200부터 399까지를 성공으로 쳐요. 포트에 연결만 되면 성공으로 보거나 컨테이너 안에서 명령을 하나 돌려 보는 방법도 있어요. 위 프로브는 "아직 살아서 일하고 있니?"를 물어요. 이걸 **liveness 프로브**라고 해요.

한 번 실패했다고 바로 다시 시작하지는 않아요. 잠깐 바빠서 답이 늦었을 수도 있거든요. kubelet이 실패를 세는 방식을 파이썬으로 흉내 내 볼게요.

```python
def kubelet(answers, threshold=3):
    fails = 0
    for t, ok in answers:                  # (시각, 답했는가)
        fails = 0 if ok else fails + 1     # 한 번이라도 답하면 0부터 다시 세요
        if fails == threshold:
            return f"{t}초: 컨테이너 다시 시작"
    return "그대로 둠"

print(kubelet([(0, True), (10, True), (20, False), (30, False), (40, False)]))  # 40초: 컨테이너 다시 시작
print(kubelet([(0, True), (10, False), (20, True), (30, False), (40, False)]))  # 그대로 둠
```

`web-2`처럼 멈추면 실패가 끊기지 않고 세 번 쌓여요. 그러면 kubelet이 컨테이너를 끝내고 새로 띄워요.[^restart] 새 프로세스는 처음부터 시작하니 서로 기다리던 스레드도 풀려요. 목록의 `RESTARTS`가 1로 올라요. liveness 프로브는 이렇게 다시 시작하면 낫는 문제를 잡아요.

## 3. readiness 프로브가 실패하면 주소 목록에서만 빼요

다시 시작해도 낫지 않는 경우가 있어요. `web` 파드가 자주 쓰는 데이터를 한 시간마다 메모리에 새로 불러온다고 해 볼게요. 불러오는 30초 동안은 요청을 받아도 제대로 답하지 못해요. 이때 다시 시작하면 불러오기를 처음부터 또 해야 해요. 그동안 요청만 다른 파드로 보내고 기다려 주는 게 맞아요.

이럴 때 "지금 요청을 받을 수 있니?"를 묻는 **readiness 프로브**를 써요. 적는 모양은 같고 이름만 `readinessProbe`예요. 실패했을 때 하는 일이 달라요. kubelet은 컨테이너를 그대로 두고 파드를 "준비 안 됨"으로 바꿔요. 그러면 Service의 주소 목록에서 그 파드가 빠져요. Service는 준비된 파드에만 요청을 넘기니까요. 로드밸런서가 헬스 체크로 멈춘 서버를 목록에서 빼는 것과 같은 일이에요([서버 네트워크 4편](../server-network/04-load-balancer.md)).

아래 그림에서 두 프로브가 실패한 뒤의 두 숫자를 비교해 보세요.

![가운데 점선으로 나뉜 두 칸. 왼쪽 liveness: 빨간 ✗ 셋 아래 빨간 web-2 새 프로세스, 빨간 다시 시작, RESTARTS 1, READY 1/1. 오른쪽 readiness: 빨간 ✗ 셋 아래 빨간 web-2 프로세스 그대로, 빨간 주소 목록에서 빠짐, RESTARTS 0, READY 0/1.](img/23/k8s23-compare.svg)
**그림 2.** liveness가 실패하면 프로세스를 새로 띄우고 readiness가 실패하면 프로세스는 두고 요청만 끊어요.
{ .fig-cap }

```text
$ kubectl get pods
NAME    READY   STATUS    RESTARTS   AGE
web-1   1/1     Running   0          3h
web-2   0/1     Running   0          3h
web-3   1/1     Running   0          3h
```

`READY`의 `0/1`은 컨테이너 하나 가운데 준비된 것이 0개라는 뜻이에요. `RESTARTS`는 그대로 0이에요. readiness 프로브는 파드가 사는 내내 물어요. 다시 성공하면 파드는 목록에 돌아와요.[^ready] 롤링 업데이트도 이 결과를 봐요. 새 파드가 준비됨이 되어야 옛 파드를 하나 내려요([8편](08-rolling-update.md)).

## 4. 늦게 뜨는 프로그램은 startup 프로브로 기다려 줘요

이번에는 다 뜨는 데 60초가 걸리는 프로그램이에요. 자바 프로그램은 시작할 때 클래스를 찾아 읽고 검사하느라 늦게 뜨기도 해요([16편](16-jvm-startup.md)). 여기에 2절의 liveness 프로브를 붙이면 일이 꼬여요. 10초마다 세 번이니 30초쯤 안에 `/healthz`가 답하지 못하면 kubelet은 컨테이너를 끝내요. 아래 그림의 위 줄을 보세요.

![위 줄 빨간 liveness만: 빨간 뜨는 중 막대 셋이 30초마다 끊기고 끝마다 다시 시작, 끝에 ⋯. 아래 줄 startup 먼저: 뜨는 중 막대가 0초부터 60초까지 이어지고 다 뜸, 그 뒤 10초마다 ✓와 liveness. 아래 시간 눈금 0초, 30초, 60초, 90초.](img/23/k8s23-start.svg)
**그림 3.** liveness만 두면 다 뜨기 전에 끝내고 다시 띄우기를 되풀이하고 startup 프로브를 두면 다 뜰 때까지 기다려요.
{ .fig-cap }

위 줄의 프로그램은 다 뜨기 전에 끝나고 다시 뜨다 또 끝나요. 영영 요청을 받지 못해요. 실패 횟수를 넉넉히 늘리면 고리는 풀리지만 일하다 멈췄을 때도 그만큼 늦게 알아채요.

그래서 다 떴는지만 묻는 startup 프로브를 따로 둬요. startup 프로브가 한 번 성공할 때까지 kubelet은 liveness와 readiness 프로브를 묻지 않아요.[^startup]

```yaml
startupProbe:
  httpGet:
    path: /healthz
    port: 8080
  periodSeconds: 10
  failureThreshold: 30   # 10초 × 30번, 300초까지 기다려요
```

그 안에 끝내 답이 없으면 그때 다시 시작해요. startup 프로브는 성공한 다음에는 다시 묻지 않아요. 뜨는 동안은 넉넉히 기다리고 다 뜬 다음에는 liveness 프로브가 짧은 간격으로 멈춤을 잡아요. 그림 3의 아래 줄이 이 모습이에요.

## 5. liveness 프로브에는 자기 상태만 넣어요

이제 `/healthz`가 무엇을 확인할지 정할 차례예요. `web`은 데이터베이스 파드 `db` 없이는 일을 못 하니 `/healthz`에서 `db` 연결까지 확인하고 싶어져요. liveness 프로브라면 위험해요. `db`가 잠깐 멈췄다고 해 볼게요.

![왼쪽 빨간 원통 db 멈춤. 빨간 화살표 셋이 오른쪽 빨간 web-1, web-2, web-3으로 가고 세 상자 모두 다시 시작. 상자마다 옆에 liveness ✗.](img/23/k8s23-cascade.svg)
**그림 4.** `db` 연결을 liveness 프로브에 넣었더니 `db` 하나가 멈추자 `web` 파드 셋이 모두 다시 시작해요.
{ .fig-cap }

`web` 파드 셋은 모두 같은 `db`를 봐요. 그래서 셋이 함께 실패하고 함께 다시 시작해요. 다시 뜬 파드도 `db`가 돌아오기 전에는 또 실패해요. 고장 난 곳은 `db`이고 `web`은 멀쩡했으니 다시 시작해서 나을 문제가 처음부터 없었어요. 공식 문서도 liveness 프로브를 잘못 쓰면 실패가 줄줄이 번질 수 있다고 적어요.[^cascade]

그래서 liveness 프로브에는 다시 시작해서 고쳐지는 자기 상태만 넣어요. "요청을 처리하는 스레드가 돌고 있나" 같은 것이에요. 바깥 사정 때문에 잠깐 일을 못 하는 상태는 readiness 프로브 쪽 일이에요. 그러면 `db`가 멈춰도 `web`은 다시 시작하지 않고 목록에서만 빠졌다가 `db`가 돌아오면 바로 요청을 받아요.

프로브를 하나도 적지 않으면 kubelet은 1절처럼 프로세스가 떠 있는지만 봐요. 멈추면 스스로 끝나 버리는 프로그램이라면 그것으로도 충분해요. 끝나면 kubelet이 다시 띄워 주니까요.

## 정리

`web-2`는 멈췄는데도 `Running`이었어요. 쿠버네티스가 프로세스가 떠 있는지만 봤기 때문이에요. 프로그램이 멈췄는지와 요청을 받을 수 있는지는 kubelet이 프로브로 프로그램에게 물어야 알아요.

liveness 프로브가 잇따라 실패하면 kubelet은 컨테이너를 다시 시작해요. 교착 상태처럼 다시 시작하면 낫는 문제를 잡아요. readiness 프로브가 실패하면 다시 시작하지 않고 Service 주소 목록에서만 빼요. 뜨는 데 오래 걸리는 프로그램은 startup 프로브로 다 뜰 때까지 다른 두 프로브를 쉬게 해요. liveness 프로브에 `db` 같은 바깥 사정을 넣으면 멀쩡한 파드가 한꺼번에 다시 시작하니 자기 상태만 넣어요.

프로그램이 읽는 설정도 파드를 다시 띄우는 까닭이 되곤 해요. 다음 편의 질문이에요. 곳마다 값이 다른 설정은 어디에 두고 바꿀 때는 어떻게 할까요?

### 새로 나온 말

- **프로브**(probe): kubelet이 정해 둔 간격마다 컨테이너에게 괜찮은지 묻는 일. 이 편에서는 10초마다 `/healthz`로 물었어요.
- **liveness 프로브**: "아직 살아서 일하니?"를 묻는 프로브. 멈춘 `web-2`에서 잇따라 세 번 실패하자 kubelet이 컨테이너를 다시 시작했어요.
- **readiness 프로브**: "지금 요청을 받을 수 있니?"를 묻는 프로브. 실패하면 컨테이너는 그대로 두고 Service 주소 목록에서만 빼요.

[^probe]: 프로브의 세 종류, 묻는 방법(`httpGet`, `tcpSocket`, `exec`, `grpc`), 200부터 399까지를 성공으로 치는 규칙이 파드 생애 문서에 있어요. `periodSeconds`의 기본값은 10, `failureThreshold`의 기본값은 3이에요. <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#container-probes>
[^restart]: liveness 프로브가 실패하면 kubelet이 컨테이너를 끝내고 파드의 다시 시작 규칙(`restartPolicy`)에 따라 다시 띄워요. <https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/>
[^ready]: readiness 프로브가 실패하면 파드의 `Ready` 상태가 거짓이 되고 Service의 주소 목록(EndpointSlice)에서 준비 안 된 주소로 바뀌어요. readiness 프로브를 적지 않으면 컨테이너가 뜨자마자 준비됨으로 봐요. <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#when-should-you-use-a-readiness-probe>
[^startup]: startup 프로브가 있으면 그 프로브가 성공할 때까지 다른 프로브를 모두 멈춰요. 문서의 예도 `failureThreshold` 30과 `periodSeconds` 10으로 300초를 기다려 줘요. <https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/#define-startup-probes>
[^cascade]: 같은 문서는 liveness 프로브를 잘못 구현하면 실패가 줄줄이 번질 수 있다고 경고해요. <https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/>
