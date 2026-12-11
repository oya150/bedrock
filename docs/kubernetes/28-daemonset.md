# DaemonSet: 노드마다 하나씩 띄우는 파드

컨테이너가 남긴 로그(프로그램이 일하며 남기는 기록)는 그 파드가 도는 노드의 디스크에 파일로 쌓여요. 노드는 파드가 도는 컴퓨터 한 대예요. 로그를 한곳에 모으려면 노드마다 그 파일을 읽어 보내는 파드가 하나씩 있어야 해요. 그런데 노드는 늘기도 하고 줄기도 해요.

이 편의 질문은 하나예요. **어떤 파드를 노드마다 꼭 하나씩 띄우려면 무엇을 적어야 할까요?** 답을 미리 말하면 개수 대신 "노드마다 하나"를 적어요. 몇몇 노드에만 띄우려면 노드에 이름표를 붙이고 그 이름표로 골라요.

!!! abstract "이 글에서 알게 되는 것"
    1. 파드 개수만 적으면 한 노드에 둘이 뜨고 빈 노드가 생길 수 있어요.
    2. 개수 대신 "노드마다 하나"를 적는 매니페스트(DaemonSet)는 노드가 들어오면 그 노드에 파드를 띄우고 노드가 빠지면 치워요.
    3. 노드에 이름표(라벨)를 붙이고 파드 쪽에 그 이름표를 적으면 고른 노드에만 띄워요. 노드의 폴더를 읽는 파드는 필요한 폴더만 읽기 전용으로 받아요.

## 1. 개수만 적으면 빈 노드가 생겨요

예시는 노드 A, B, C 세 대와 로그 수집 파드 `log-agent`예요. 처음에는 늘 쓰던 Deployment로 띄웠어요. Deployment는 파드를 몇 개, 어떤 모습으로 띄울지 적는 매니페스트예요([7편](07-reconcile-loop.md)). 노드가 셋이니 `replicas: 3`을 적었어요. 그런데 파드 목록을 보니 이래요.

```text
$ kubectl get pods -o wide
NAME                        READY   STATUS    IP          NODE
log-agent-6f9c8d7b5-2xkqp   1/1     Running   10.1.0.12   node-a
log-agent-6f9c8d7b5-h7rtz   1/1     Running   10.1.0.13   node-a
log-agent-6f9c8d7b5-p4mwn   1/1     Running   10.1.1.20   node-b
```

노드 A에 둘, 노드 B에 하나가 떴고 노드 C에는 없어요. 노드 C의 로그는 아무도 읽지 않아요. Deployment가 지키는 건 "`log-agent` 3개"뿐이에요. 어느 노드에 놓을지는 스케줄러(새 파드를 놓을 노드를 고르는 부품, [22편](22-scheduler.md))가 정해요. 스케줄러는 같은 파드를 되도록 흩어 놓으려 하지만 노드마다 하나씩 놓겠다고 약속하지는 않아요. 그때 노드 C에 자리가 모자라면 노드 A에 둘이 놓여요.

## 2. DaemonSet은 개수 대신 노드마다 하나를 적어요

개수로는 막을 수 없으니 원하는 상태를 바꿔 적어요. 파드 틀만 적고 개수는 적지 않으면 노드마다 그 파드를 하나씩 띄우는 매니페스트가 **DaemonSet**이에요. 데몬(daemon)은 눈에 띄지 않게 늘 돌며 바탕 일을 하는 프로그램을 부르는 이름이에요.

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: log-agent
spec:
  selector:
    matchLabels:
      app: log-agent
  template:
    metadata:
      labels:
        app: log-agent
    spec:
      containers:
      - name: log-agent
        image: log-agent:1.0
```

`replicas` 줄이 없고 나머지는 Deployment와 같아요. 아래 그림에서 왼쪽과 오른쪽의 노드 C를 비교해 보세요.

![두 칸. 왼쪽 Deployment replicas: 3 칸에 노드 A, B, C. 노드 A에 log-agent 둘, 노드 B에 하나, 빨간 노드 C에는 빨간 글씨 없음. 오른쪽 DaemonSet 칸에 노드 A, B, C마다 log-agent 하나씩.](img/28/k8s28-spread.svg)
**그림 1.** 개수만 적으면 노드 C가 비고 DaemonSet은 세 노드에 하나씩 띄워요.
{ .fig-cap }

이 일은 DaemonSet 컨트롤러가 해요. 컨트롤러는 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램이에요([7편](07-reconcile-loop.md)). Deployment 컨트롤러는 파드 수를 셌어요. DaemonSet 컨트롤러는 노드 목록을 한 줄씩 보며 그 노드에 `log-agent`가 있는지 봐요. 없는 노드에는 띄우고 둘이 된 노드에서는 하나를 치워요.

```text
$ kubectl get daemonset log-agent
NAME        DESIRED   CURRENT   READY   NODE SELECTOR   AGE
log-agent   3         3         3       <none>          1m
```

`DESIRED`는 띄워야 할 파드 수이고 여기서는 노드 수와 같아요. 노드 수가 바뀌어도 매니페스트는 그대로예요.

```text
노드 A·B·C       → log-agent 3개
노드 D가 들어옴   → 컨트롤러가 노드 D에 하나 띄움 → 4개
노드 C를 뺌       → 노드 C의 log-agent도 치움   → 3개
```

노드가 빠질 때 그 노드의 파드를 다른 노드로 옮기지 않아요. 노드 C의 로그를 읽던 파드라서 노드 C가 없으면 할 일도 없어요.[^ds]

어느 노드에서 해도 되는 일은 DaemonSet으로 띄우지 않아요. 웹 서버처럼 바쁠 때 개수를 늘리면 되는 파드를 DaemonSet으로 띄우면 노드가 늘 때마다 쓰지 않을 파드도 따라 늘어요. DaemonSet 파드가 CPU와 메모리를 예약하면(requests, [10편](10-requests-limits.md)) 그 예약이 노드마다 빠지니 되도록 가볍게 만들어요.

## 3. 노드의 폴더는 hostPath로 읽기 전용으로 받아요

`log-agent`가 노드마다 있어야 하는 까닭은 읽을 파일이 그 노드의 디스크에 있어서예요. 그런데 컨테이너는 노드의 파일을 보지 못해요. 프로세스가 볼 수 있는 범위를 나누는 칸막이인 리눅스 네임스페이스 안에서 돌기 때문이에요([1편](01-container.md)). 그래서 노드의 폴더 하나를 컨테이너 안에 이어 붙여 달라고 적어요. 노드의 폴더를 그대로 여는 볼륨을 **hostPath**라고 해요.[^hostpath]

```yaml
    spec:
      containers:
      - name: log-agent
        image: log-agent:1.0
        volumeMounts:
        - name: pod-logs
          mountPath: /var/log/pods
          readOnly: true          # 읽기만
      volumes:
      - name: pod-logs
        hostPath:
          path: /var/log/pods     # 노드의 폴더
```

`volumes`에서 노드의 `/var/log/pods` 폴더를 열고 `volumeMounts`에서 컨테이너 안 같은 자리에 붙여요. 쿠버네티스는 컨테이너 로그를 보통 노드의 이 폴더 아래에 둬요.[^logs] 아래 그림에서 빨간 화살표를 보세요. 이 편의 화살표는 로그가 가는 길이에요.

![노드 A 상자 안에 web 파드와 빨간 log-agent 파드, 아래에 노드 디스크 /var/log/pods. web에서 폴더로 화살표와 씀, 폴더에서 log-agent로 빨간 화살표와 빨간 글씨 읽기만. log-agent에서 노드 밖 로그 저장소로 화살표.](img/28/k8s28-hostpath.svg)
**그림 2.** `web`이 노드 디스크에 쓴 로그를 `log-agent`가 읽기만 해서 노드 밖 로그 저장소로 보내요.
{ .fig-cap }

hostPath는 노드의 파일을 컨테이너에 열어 주는 것이라 위험해요. 쓰기까지 열면 컨테이너가 노드의 파일을 고칠 수 있어요. 공식 문서도 되도록 피하고 꼭 써야 하면 필요한 폴더만 읽기 전용으로 붙이라고 해요.[^hostpath] `readOnly: true`가 그 줄이에요. 꼭 필요한 만큼만 권한을 주는 최소 권한과 같은 생각이에요([18편](18-least-privilege.md)).

## 4. 라벨로 고른 노드에만 띄울 수 있어요

모든 노드에 있을 필요가 없는 파드도 있어요. 노드 A와 C에만 빠른 디스크(SSD)를 달았고 그 디스크 상태를 살피는 파드 `disk-check`를 띄운다고 해 볼게요. 먼저 두 노드에 라벨(이름표)을 붙여요.

```text
$ kubectl label node node-a disk=ssd
node/node-a labeled
$ kubectl label node node-c disk=ssd
node/node-c labeled
```

DaemonSet의 파드 틀에는 `nodeSelector`를 적어요. 파드가 갈 노드를 라벨로 고르는 자리예요([22편](22-scheduler.md)).

```yaml
  template:
    spec:
      nodeSelector:
        disk: ssd
```

아래 그림에서 빨간 라벨과 파드를 짝지어 보세요.

![위에 nodeSelector: disk: ssd 상자. 노드 A와 노드 C 안에 빨간 disk: ssd 라벨과 빨간 disk-check 파드. 가운데 노드 B에는 라벨이 없고 회색 글씨 안 뜸.](img/28/k8s28-select.svg)
**그림 3.** `disk: ssd` 라벨이 붙은 노드 A와 C에만 `disk-check`가 떴어요.
{ .fig-cap }

이제 컨트롤러는 라벨이 맞는 노드만 봐요. 나중에 노드 B에 SSD를 달고 같은 라벨을 붙이면 노드 B에도 `disk-check`가 떠요. 라벨을 떼면 그 노드의 `disk-check`를 치워요.[^select]

??? info "심화: 이미지를 바꾸면 어떤 순서로 바꿔 끼우나요?"
    DaemonSet 파드의 이미지를 바꾸는 동안 로그가 끊기는지 궁금할 때 보는 칸이에요. 이미지를 `log-agent:1.1`로 바꾸면 Deployment처럼 파드를 하나씩 바꿔 끼워요([8편](08-rolling-update.md)). 다만 따로 정하지 않으면 한 노드에서 옛 파드를 먼저 내리고 새 파드를 띄워요. 한 번에 한 노드씩이에요.[^update] 그동안 그 노드의 로그 읽기가 잠깐 멈춰요.

    `maxSurge`에 1을 적으면 새 파드를 먼저 띄우고 옛 파드를 내려요. 그러면 잠깐 한 노드에 `log-agent`가 둘 떠서 같은 로그를 두 번 보낼 수 있어요. 노드의 같은 자리를 둘이 함께 쓰면 안 되는 파드라면 기본값대로 둬요.

## 정리

노드마다 하나씩 있어야 하는 파드를 개수로 적으면 한 노드에 둘이 뜨고 빈 노드가 생겨요. DaemonSet은 개수 대신 "노드마다 하나"를 원하는 상태로 적어요. 컨트롤러가 노드 목록을 보며 빈 노드에 띄우고 빠진 노드의 파드를 치우니 파드 수는 늘 노드 수와 같아요. 노드에 라벨을 붙이고 `nodeSelector`를 적으면 고른 노드에만 띄워요.

로그 수집처럼 노드의 파일을 읽는 파드는 hostPath로 필요한 폴더만 읽기 전용으로 받아요. 지금까지 Deployment, StatefulSet, DaemonSet을 매니페스트로 적어 보냈어요. [29편](29-api-server-etcd.md)에서는 그 매니페스트가 어디에 모이는지 봐요. 여러 부품이 같은 클러스터 상태를 함께 고치는데 어떻게 하나로 맞을까요?

### 새로 나온 말

- **DaemonSet**: 개수 대신 "노드마다 하나"를 적는 매니페스트. 노드 A, B, C에 `log-agent`를 하나씩 띄웠어요.
- **hostPath**: 노드의 폴더를 컨테이너 안에 그대로 이어 붙이는 볼륨. `log-agent`는 노드의 `/var/log/pods`를 읽기 전용으로 받았어요.

[^ds]: 쿠버네티스 문서 "DaemonSet". DaemonSet은 모든 노드나 고른 노드에서 파드가 하나씩 돌게 해요. 노드가 들어오면 그 노드에 파드를 더하고 노드가 빠지면 그 파드를 치워요. 쓰임새로 노드마다 도는 저장소 프로그램, 로그 모으기, 노드 지켜보기를 들어요. <https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/>
[^hostpath]: 쿠버네티스 문서 "Volumes"의 hostPath 절. hostPath는 보안 위험이 많아 되도록 피하라고 하고 꼭 써야 하면 필요한 파일이나 폴더만 읽기 전용으로 붙이라고 해요. <https://kubernetes.io/docs/concepts/storage/volumes/#hostpath>
[^logs]: 쿠버네티스 문서 "Logging Architecture". 컨테이너가 화면에 낸 출력은 노드의 파일로 적히고 kubelet은 보통 `/var/log/pods` 아래에 둬요. 같은 문서는 노드마다 로그를 모으는 프로그램을 두려면 DaemonSet으로 띄우기를 권해요. <https://kubernetes.io/docs/concepts/cluster-administration/logging/>
[^select]: 같은 DaemonSet 문서의 Running Pods on select Nodes 절. 파드 틀에 `nodeSelector`를 적으면 라벨이 맞는 노드에만 파드를 띄워요. <https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/#running-pods-on-select-nodes>
[^update]: 쿠버네티스 문서 "Perform a Rolling Update on a DaemonSet". `RollingUpdate` 방식에서 `maxUnavailable`은 기본 1이고 `maxSurge`는 기본 0이에요. <https://kubernetes.io/docs/tasks/manage-daemon/update-daemon-set/>
