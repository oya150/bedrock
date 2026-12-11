# 조정 루프: 쿠버네티스가 원하는 상태를 지키는 방법

쿠버네티스는 컴퓨터 여러 대에 프로그램을 나눠 띄우고 돌보는 프로그램이에요. 여기서 웹 서버 파드 하나가 이상하게 굴어서 지웠어요. 지웠다는 답이 왔는데 목록을 다시 보니 파드는 여전히 세 개이고 처음 보는 이름이 하나 끼어 있어요.

이 편의 질문은 하나예요. **쿠버네티스는 명령을 어떻게 따를까요?** 답을 미리 말하면 쿠버네티스는 명령을 한 번 실행하고 끝내지 않아요. 원하는 상태를 적어 두면 컨트롤러라는 프로그램이 지금 상태와 계속 비교해서 맞춰요.

!!! abstract "이 글에서 알게 되는 것"
    1. 쿠버네티스에는 "파드 3개"처럼 원하는 모습을 적은 문서(매니페스트)를 보내요. 만드는 순서는 적지 않아요.
    2. 원하는 상태와 지금 상태를 계속 비교해서 차이만큼 만들거나 지우는 프로그램(컨트롤러)이 그 모습을 지켜요. 이 되풀이를 조정 루프라고 해요.
    3. 그래서 지운 파드는 다시 생겨요. 명령으로 바꾼 개수는 문서를 다시 보내면 덮이니 오래 남길 바꿈은 문서를 고쳐서 보내요.

## 1. 지운 파드가 몇 초 만에 다시 생겨요

쿠버네티스는 컨테이너를 파드라는 단위로 띄워요. 컨테이너는 커널을 같이 쓰는 보통 프로세스에 칸막이와 사용량 한도를 씌운 것이에요([1편](01-container.md)). 파드는 함께 뜨는 컨테이너 묶음이고 이 편에서는 파드 하나에 컨테이너 하나예요. 파드가 실제로 도는 컴퓨터 한 대는 노드라고 불러요.

쿠버네티스에는 `kubectl`이라는 명령 도구로 말을 걸어요. 아래는 웹 서버 파드 목록을 보고 하나를 지운 다음 다시 목록을 본 화면이에요.

```text
$ kubectl get pods
NAME             READY   STATUS    RESTARTS   AGE
web-6d4c-k2p4q   1/1     Running   0          2d
web-6d4c-m8x1z   1/1     Running   0          2d
web-6d4c-t5r7v   1/1     Running   0          2d
$ kubectl delete pod web-6d4c-k2p4q
pod "web-6d4c-k2p4q" deleted
$ kubectl get pods
NAME             READY   STATUS    RESTARTS   AGE
web-6d4c-m8x1z   1/1     Running   0          2d
web-6d4c-t5r7v   1/1     Running   0          2d
web-6d4c-w8n3m   1/1     Running   0          3s
```

지우라는 명령은 따랐어요. `k2p4q`는 목록에 없어요. 그런데 나이(AGE)가 3초인 `w8n3m`이 새로 생겨서 다시 세 개예요.[^name] 아무도 만들라고 하지 않았는데 누가 만들었을까요? 답은 처음에 이 파드들을 띄울 때 보낸 문서에 있어요.

## 2. 원하는 상태는 매니페스트에 적어 보내요

웹 서버 파드 셋은 아래 파일 `web.yaml`로 띄웠어요. 줄이 많지만 지금 볼 곳은 `replicas`와 `image` 두 줄이에요.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 3              # 파드를 3개 띄워 두기
  selector:
    matchLabels:
      app: web
  template:                # 파드 하나의 모습
    metadata:
      labels:
        app: web
    spec:
      containers:
      - name: web
        image: nginx:1.25  # 이 이미지로 컨테이너를 띄우기
```

`image`는 컨테이너를 만드는 틀인 이미지의 이름이에요([2편](02-image-layers.md)). `kind: Deployment`는 문서의 종류예요. Deployment는 파드를 몇 개, 어떤 모습으로 띄울지 적는 종류예요.

이 파일 어디에도 "파드를 만들어라"는 말은 없어요. 파드 3개가 떠 있는 모습만 있어요. 이렇게 원하는 상태를 적은 문서를 **매니페스트**(manifest)라고 해요.[^manifest] 매니페스트는 `kubectl apply -f web.yaml`로 보내요. 받는 쪽은 API 서버예요. 쿠버네티스에 무엇을 알리거나 묻는 일은 모두 이 접수 창구를 거쳐요. API 서버는 받은 문서를 저장소에 원하는 상태로 남겨요.[^etcd]

아래 그림에서 저장소와 노드의 숫자를 비교해 보세요. 화살표는 이 편에서 문서나 요청이 가는 길이에요.

![왼쪽 web.yaml 문서에 kind: Deployment, replicas: 3, image: nginx:1.25 세 줄이 있고 replicas: 3이 빨갛다. 화살표가 API 서버 상자로 가고 다시 저장소 원통으로 간다. 원통 안에 빨간 원하는 상태 파드 3개. 오른쪽 아래 노드 A와 노드 B 둥근 네모는 비어 있고 아래에 지금 상태 파드 0개.](img/07/k8s07-manifest.svg)
**그림 1.** 저장소에는 원하는 상태 "파드 3개"가 남았지만 노드에는 아직 파드가 하나도 없어요.
{ .fig-cap }

문서를 저장해 뒀을 뿐이라 노드에는 아직 아무것도 뜨지 않았어요. 누군가 이 상태를 실제로 만들어야 해요.

## 3. 컨트롤러가 원하는 상태와 지금 상태의 차이를 메워요

방의 온도 조절기를 떠올려 보세요. 22도에 맞춰 두면 히터를 언제 켜고 끌지는 조절기가 정해요. 방이 22도가 된 다음에도 온도를 계속 재다가 창문을 열어 식으면 히터를 다시 켜요. 쿠버네티스에서 이 조절기 노릇을 하는 프로그램이 **컨트롤러**(controller)예요.[^ctrl] 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램이에요.

Deployment를 맡은 컨트롤러가 하는 일을 파이썬으로 흉내 내 볼게요. `desired`는 저장소에 적힌 원하는 개수이고 `pods`는 지금 떠 있는 파드예요.

```python
import itertools

desired = 3                    # 원하는 상태: 파드 3개
pods = []                      # 지금 상태: 떠 있는 파드
ids = itertools.count(1)

def reconcile():
    diff = desired - len(pods)
    for _ in range(diff):      # 모자라면 만들고
        pods.append(f"web-{next(ids)}")
    for _ in range(-diff):     # 넘치면 지워요
        pods.pop()
    print(f"차이 {diff:+d} → {pods}")

reconcile()                    # 처음 한 번
pods.remove("web-1")           # 누가 파드 하나를 지웠어요
reconcile()
reconcile()                    # 차이가 없으면 아무것도 안 해요
```

```text
차이 +3 → ['web-1', 'web-2', 'web-3']
차이 +1 → ['web-2', 'web-3', 'web-4']
차이 +0 → ['web-2', 'web-3', 'web-4']
```

`reconcile()`은 "무엇을 만들어라"를 받지 않아요. 부를 때마다 원하는 개수와 지금 개수를 비교하고 그 차이만큼만 움직여요. 처음에는 3개가 모자라서 3개를 만들었어요. 하나가 지워지자 1개를 만들었고 차이가 없을 때는 아무것도 하지 않았어요.

진짜 컨트롤러는 이 함수를 멈추지 않고 되풀이해요. 아래 그림의 세 상자를 화살표 따라 돌아 보세요.

![원 모양으로 이어진 세 상자. 위 지켜보기, 지금 상태. 오른쪽 아래 비교하기, 원하는 상태와 지금 상태. 왼쪽 아래 맞추기, 차이만큼 만들기 또는 지우기. 빨간 화살표가 세 상자를 한 방향으로 돈다. 가운데 빨간 글씨 되풀이.](img/07/k8s07-loop.svg)
**그림 2.** 지켜보고 비교하고 맞춘 다음 다시 지켜보기로 돌아가요.
{ .fig-cap }

이렇게 지켜보기, 비교하기, 맞추기를 멈추지 않고 되풀이하는 것을 **조정 루프**(reconcile loop)라고 해요.[^loop] 쿠버네티스에는 컨트롤러가 여럿 있어요. Deployment, 노드, Service([9편](09-service.md))처럼 맡은 것마다 하나씩 자기 조정 루프를 돌려요.

## 4. 지운 파드는 컨트롤러가 다시 채워요

1절로 돌아가요. `kubectl delete pod`가 바꾼 것은 노드에 떠 있던 파드, 곧 지금 상태예요. 지금 상태는 3개에서 2개가 됐고 저장소의 원하는 상태는 여전히 3개예요. 아래 그림에서 지운 직후와 맞춘 뒤를 비교해 보세요.

![두 장면. 왼쪽 지운 직후: 원하는 3 지금 2. 노드 안 파드 칸 셋 가운데 k2p4q가 빨간 점선과 가위표로 지워져 있고 m8x1z, t5r7v는 보통. 오른쪽 맞춘 뒤: 원하는 3 지금 3. m8x1z, t5r7v 옆에 빨간 w8n3m. 두 장면 사이 화살표 위에 컨트롤러 1개 만들기.](img/07/k8s07-refill.svg)
**그림 3.** 하나가 지워져 2개가 되자 컨트롤러가 차이 1을 보고 `w8n3m`을 만들어 3개로 맞췄어요.
{ .fig-cap }

컨트롤러는 그동안에도 지켜보고 있었어요. 원하는 건 3개인데 지금은 2개라서 하나를 새로 만들어 달라고 했어요. 그게 `w8n3m`이에요. 쿠버네티스는 지우라는 명령을 따랐고 그다음 컨트롤러가 원하는 상태대로 다시 채웠어요. 노드가 고장 나서 파드가 사라질 때도 같은 길로 채워요([30편](30-node-failure.md)).

여기에 질문의 답이 있어요. "파드 하나를 더 만들어라" 같은 명령은 한 번 돌고 끝나요. 그 파드가 나중에 죽어도 명령은 다시 돌지 않아요. 원하는 상태는 컨트롤러가 도는 동안 계속 지켜져요. 그래서 쿠버네티스에서 오래 가는 것은 명령보다 저장소에 적힌 원하는 상태예요.

## 5. 오래 남길 바꿈은 매니페스트를 고쳐서 보내요

개수를 명령으로 바꿀 수도 있어요. 급하게 파드를 5개로 늘리려고 `kubectl scale deployment web --replicas=5`를 쳤다고 해 볼게요. 이 명령은 저장소의 원하는 상태를 5로 고쳐요. 지금 상태를 건드린 게 아니어서 컨트롤러는 되돌리지 않고 파드를 5개로 맞춰요.

문제는 그다음이에요. 며칠 뒤 누가 이미지를 바꾸려고 `web.yaml`을 다시 보냈어요.

```text
kubectl scale --replicas=5     저장소 5 → 파드 5개
kubectl apply -f web.yaml      저장소 3 → 파드 3개   ← 파일의 replicas: 3이 덮어씀
```

파일에는 여전히 `replicas: 3`이 적혀 있어서 apply가 저장소의 5를 3으로 덮어써요.[^scale] 컨트롤러는 새 원하는 상태를 보고 파드 2개를 지워요. 파일과 저장소가 어긋나 있으면 다음 apply가 언제든 저장소 쪽을 덮어써요.

그래서 앞으로도 남아야 하는 바꿈은 파일을 고쳐서 보내요. `web.yaml`의 `replicas`를 2로 고쳐 apply하면 3절의 흉내에서 `desired = 2`로 바꾸고 `reconcile()`을 부른 것과 같아요.

```text
차이 -1 → ['web-2', 'web-3']
```

이번에 지운 파드는 다시 생기지 않아요. 파일과 저장소가 둘 다 2라서 다음 apply가 와도 그대로예요.

같은 생각으로 다른 일도 고를 수 있어요. 파드 하나가 이상하게 굴면 그 파드를 지워도 돼요. 컨트롤러가 원하는 상태대로 새 파드를 채워 줘요. 목록이나 기록을 보는 명령(`kubectl get`, `kubectl logs`)은 상태를 바꾸지 않으니 마음 놓고 써요.

??? info "심화: 컨트롤러는 파드를 직접 띄우지 않아요"
    파드가 노드에 실제로 어떻게 뜨는지 궁금할 때 보는 칸이에요. 그림을 쉽게 하려고 줄인 곳이 있어요.

    컨트롤러는 API 서버에 "파드를 이렇게 만들어 주세요"라는 문서를 남길 뿐이에요. 새 파드를 놓을 노드를 고르는 부품인 스케줄러([22편](22-scheduler.md))가 노드가 정해지지 않은 파드를 보고 노드를 골라요. 노드마다 떠서 파드를 띄우고 돌보는 프로그램인 kubelet이 자기 노드에 배정된 파드를 보고 컨테이너를 띄워요.[^parts] 이 부품들도 모두 API 서버에서 원하는 상태를 읽고 자기 몫을 맞춰요. 그래서 하나가 잠시 멈췄다 돌아와도 밀린 차이를 그때 맞추면 돼요.

    Deployment와 파드 사이에는 ReplicaSet이라는 묶음이 하나 더 있어요. 왜 있는지는 [8편](08-rolling-update.md)에서 봐요.

## 정리

쿠버네티스에는 "파드 3개"처럼 원하는 상태를 매니페스트에 적어 보내요. API 서버가 이 문서를 저장소에 남기고 컨트롤러가 원하는 상태와 지금 상태를 계속 비교해서 차이만큼 파드를 만들거나 지워요. 이 되풀이가 조정 루프예요. 그래서 파드를 지우면 지우라는 명령은 따르지만 컨트롤러가 곧 다시 채워요.

명령으로 바꾼 원하는 상태는 파일을 다시 보내면 덮여요. 오래 남길 바꿈은 매니페스트를 고쳐서 보내요.

다음 편은 매니페스트의 한 줄을 고친 다음 이야기예요. 설정 한 줄 바꿨는데 왜 파드가 전부 다시 뜰까요?

### 새로 나온 말

- **매니페스트**(manifest): 원하는 상태를 적은 문서. `web.yaml`에는 `replicas: 3`과 `image: nginx:1.25`가 적혀 있어요.
- **컨트롤러**(controller): 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램. 원하는 3개, 지금 2개를 보고 하나를 더 만들어 달라고 했어요.
- **조정 루프**(reconcile loop): 지켜보기, 비교하기, 맞추기를 멈추지 않고 되풀이하는 것.

[^name]: Deployment가 만든 파드 이름은 `Deployment 이름-틀의 지문-무작위 글자` 꼴이에요. 가운데 지문은 [8편](08-rolling-update.md)에서 봐요. 이 갈래 예시에서는 지문을 네 글자로 줄여 적어요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#pod-template-hash-label>
[^manifest]: 공식 문서는 이런 문서를 record of intent(의도를 적은 기록)라고 불러요. `kubectl`에 넘기는 이 파일을 매니페스트라고 하고 보통 YAML 형식으로 써요. <https://kubernetes.io/docs/concepts/overview/working-with-objects/>
[^etcd]: 이 저장소의 이름은 etcd예요. 쿠버네티스의 모든 상태를 담는 키-값 저장소이고 [29편](29-api-server-etcd.md)에서 다뤄요. <https://kubernetes.io/docs/concepts/architecture/#etcd>
[^ctrl]: 쿠버네티스 공식 문서도 컨트롤러를 설명하며 방의 온도 조절기를 예로 들어요. <https://kubernetes.io/docs/concepts/architecture/controller/>
[^loop]: 공식 문서는 control loop(제어 루프)라는 이름을 써요. 컨트롤러가 차이를 맞추는 일을 흔히 reconcile(조정)이라고 불러서 reconcile loop라는 이름도 자주 보여요. <https://kubernetes.io/docs/concepts/architecture/controller/>
[^scale]: `kubectl scale`로 바꾼 개수는 매니페스트를 다시 apply하면 매니페스트에 적힌 값으로 돌아가요. Deployment 문서의 Replicas 절에 적혀 있어요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#replicas>
[^parts]: 스케줄러(kube-scheduler)와 kubelet이 하는 일은 공식 문서의 구성 요소 설명에 있어요. <https://kubernetes.io/docs/concepts/architecture/>
