# 노드 고장: 죽은 노드의 파드가 옮겨 가는 길

노드는 파드가 도는 컴퓨터 한 대예요. 전원이 나가거나 네트워크가 끊겨 노드 한 대가 갑자기 사라질 때가 있어요. 그 노드에서 돌던 파드는 다른 노드에서 다시 떠야 해요. 그런데 어떤 파드는 몇 분 안에 옮겨 가고 어떤 파드는 사람이 손댈 때까지 그대로 있어요.

이 편의 질문은 하나예요. **노드 한 대가 갑자기 꺼지면 그 노드의 파드는 어떻게 다른 노드로 옮겨 갈까요?** 답을 미리 말하면 신호가 끊긴 노드에 표시를 붙이고 정해 둔 시간을 기다려요. 그다음 파드를 내보내요. 다만 자기 디스크를 쓰는 StatefulSet 파드는 노드가 정말 멈췄다고 사람이 확인해 줄 때까지 옮기지 않아요.

!!! abstract "이 글에서 알게 되는 것"
    1. 노드가 보내던 "살아 있어요" 신호(하트비트)가 끊기면 쿠버네티스는 그 노드를 "모름" 상태로 바꾸고 그 노드의 파드를 주소 목록에서 빼요.
    2. 노드에 "닿을 수 없음" 표시를 붙이고 정해 둔 시간(기본 300초)을 기다린 다음 파드를 내보내요. Deployment는 다른 노드에 새 파드를 채워요.
    3. 쿠버네티스는 노드가 꺼졌는지 선만 끊겼는지 알 수 없어요. 그래서 StatefulSet 파드와 그 디스크는 사람이 확인해 줄 때까지 옮기지 않아요.

## 1. 신호가 끊기면 노드를 Unknown으로 바꿔요

예시는 노드 A, B, C 세 대예요. 웹 서버 Deployment `web`의 파드 셋이 노드마다 하나씩 있어요. 데이터베이스는 StatefulSet `db`의 파드 `db-0`, `db-1`, `db-2`로 띄웠어요. StatefulSet은 파드에 번호 붙은 이름과 파드마다 디스크를 주어 다시 떠도 같은 이름과 디스크를 쓰게 해요([27편](27-statefulset.md)). 그 가운데 `db-0`이 노드 B에서 디스크 `data-db-0`을 붙여 쓰고 있어요. 이제 노드 B의 전원이 나가요.

쿠버네티스는 노드 B 안을 들여다볼 수 없어요. 그래서 노드마다 떠서 파드를 띄우고 돌보는 프로그램인 kubelet이 정해 둔 간격마다 API 서버에 "살아 있어요"라고 적어요. 모든 부품이 상태를 주고받는 창구가 API 서버예요([29편](29-api-server-etcd.md)). 노드가 정해 둔 간격마다 보내는 이 신호를 **하트비트**(heartbeat)라고 해요([분산 시스템 6편](../distributed/06-failure-detection.md)).[^beat]

컨트롤 플레인에는 노드를 맡은 컨트롤러가 있어요. 컨트롤러는 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램이에요([7편](07-reconcile-loop.md)). 이 노드 컨트롤러가 하트비트를 지켜보다가 정해 둔 시간 동안 하나도 오지 않으면 노드 B를 Unknown으로 바꿔요.

```text
$ kubectl get nodes
NAME     STATUS     AGE
node-a   Ready      30d
node-b   NotReady   30d
node-c   Ready      30d

$ kubectl describe node node-b
Conditions:
  Type    Status    Reason              Message
  Ready   Unknown   NodeStatusUnknown   Kubelet stopped posting node status.
```

목록에서는 `NotReady`로 보이고 자세히 보면 `Unknown`이에요. 이름 그대로 "모름"이에요. 신호가 끊긴 까닭이 꺼짐인지, 잠깐 멈춤인지, 네트워크 끊김인지, 느림인지 밖에서는 똑같아 보여서예요.

## 2. 주소 목록에서 빼고 "닿을 수 없음" 테인트를 붙여요

노드 B가 Unknown이 되면 노드 컨트롤러는 두 가지를 해요.

첫째, 노드 B의 파드를 모두 준비되지 않음으로 바꿔요.[^node] Service는 바뀌지 않는 이름과 주소를 주고 뒤에 선 파드 목록을 챙겨요([9편](09-service.md)). 그 목록에는 준비된 파드만 올라요. 그래서 노드 B의 `web` 파드가 목록에서 빠지고 요청은 노드 A와 C의 `web`으로만 가요. 신호가 끊기고 목록에서 빠지기까지 노드 B로 간 요청만 실패해요.

둘째, 노드 B에 테인트를 붙여요. 테인트는 노드에 붙여 파드를 밀어내는 표시예요([22편](22-scheduler.md)).

```text
$ kubectl describe node node-b
Taints:   node.kubernetes.io/unreachable:NoExecute
          node.kubernetes.io/unreachable:NoSchedule
```

`NoSchedule`이 붙으면 스케줄러는 새 파드를 노드 B에 놓지 않아요. `NoExecute`는 한 걸 더 해요. 이미 그 노드에 있는 파드도 나가게 해요.[^taint] 그런데 표시가 붙자마자 파드가 나가지는 않아요.

## 3. 정해 둔 시간을 기다린 다음 파드를 내보내요

기본 설정에서는 파드가 만들어질 때 아래 줄을 저절로 받아요. 매니페스트에 적지 않아도 API 서버가 저장하기 전에 채워 넣어요.[^taint]

```yaml
tolerations:
- key: node.kubernetes.io/unreachable
  operator: Exists
  effect: NoExecute
  tolerationSeconds: 300      # 이 표시를 300초까지 견뎌요
```

톨러레이션은 테인트를 견딘다고 적는 자리예요([22편](22-scheduler.md)). 그래서 노드 B의 파드는 표시가 붙고도 300초 동안 그대로 있어요. 왜 바로 옮기지 않을까요? 노드가 잠깐 끊겼다 돌아오는 일이 드물지 않아서예요. 그럴 때마다 파드를 옮기면 새 노드에서 이미지를 받고 프로그램을 다시 시작해야 해요. 조금 기다려서 돌아오면 그 수고를 아껴요. 이 시간은 파드마다 매니페스트에 적어서 바꿀 수 있어요.

300초가 지나면 노드 컨트롤러가 노드 B의 파드를 지워 달라고 API 서버에 요청해요. 이렇게 노드에서 파드를 쫓아내는 일을 **내보내기**(eviction)라고 해요. 아래 그림에서 빨간 구간을 보세요.

![왼쪽에서 오른쪽으로 가는 시간 줄 위에 점 넷. 신호 끊김, 빨간 NotReady · 테인트, 빨간 내보내기, 노드 C에 새 web. 신호 끊김과 NotReady 사이 위에 정해 둔 시간. NotReady와 내보내기 사이가 빨간 굵은 선이고 위에 빨간 300초 (기본).](img/30/k8s30-time.svg)
**그림 1.** 표시가 붙고 300초를 기다린 다음에야 파드를 내보내고 노드 C에 새 `web`이 떠요.
{ .fig-cap }

Deployment 컨트롤러는 지워지는 중인 파드를 개수에 넣지 않아요. 원하는 건 셋인데 지금은 둘이니 하나를 더 만들어요. 스케줄러는 표시가 붙은 노드 B를 빼고 노드 C를 골라요.

```text
$ kubectl get pods -o wide
NAME                  STATUS        NODE
web-6b7d9f5c4-q2kzn   Running       node-a
web-6b7d9f5c4-x8vtp   Terminating   node-b
web-6b7d9f5c4-m3hdw   Running       node-c
web-6b7d9f5c4-r5jfn   Running       node-c
db-0                  Terminating   node-b
```

`web`은 노드 C에 새 파드 `r5jfn`이 떴어요. 그런데 노드 B의 두 파드는 `Terminating`(지우는 중)에 머물러 있고 `db-0`은 어디에도 새로 뜨지 않았어요.

## 4. 꺼진 노드의 파드는 지우는 중에 머물러요

파드를 지우는 보통 길은 이래요. API 서버가 파드에 "지우는 중"이라고 적으면 그 노드의 kubelet이 컨테이너를 멈추고 "멈췄어요"라고 알려요. 그제야 파드가 목록에서 사라져요.[^term] 노드 B의 kubelet은 전원이 나가서 이 마지막 말을 할 수 없어요.

노드가 꺼졌으면 컨테이너도 멈췄을 테니 그냥 지우면 되지 않을까요? 쿠버네티스는 노드 B가 꺼졌는지 알 수 없어요. 아래 두 칸에서 컨트롤 플레인이 보는 것과 노드 B 안을 비교해 보세요. 이 편의 화살표는 디스크에 쓰는 길이에요.

![두 칸. 칸마다 위에 컨트롤 플레인 신호 없음. 왼쪽 칸 전원 꺼짐: 흐린 노드 B 꺼짐. 빨간 오른쪽 칸 선만 끊김: 컨트롤 플레인과 노드 B 사이 선에 빨간 가위표, 노드 B 안에 빨간 db-0 쓰는 중에서 빨간 화살표가 디스크 data-db-0으로 간다.](img/30/k8s30-same.svg)
**그림 2.** 두 칸 모두 컨트롤 플레인에는 "신호 없음"으로 보이지만 오른쪽 노드 B에서는 `db-0`이 아직 디스크에 쓰고 있어요.
{ .fig-cap }

왼쪽은 정말 전원이 나간 경우이고 오른쪽은 노드 B는 멀쩡한데 네트워크만 끊긴 경우예요. 오른쪽 노드 B의 컨테이너는 계속 돌아요.

`web`은 두 경우 모두 괜찮아요. 오른쪽처럼 옛 `web`이 아직 돌아도 주소 목록에서 빠졌으니 요청이 오지 않아요. 잠깐 넷이 함께 돌아도 어느 `web`이 받든 결과가 같아서 탈이 없어요. 그래서 Deployment는 옛 파드가 정말 멈췄는지 기다리지 않고 새 파드를 띄워요.

## 5. StatefulSet 파드는 사람이 확인할 때까지 옮기지 않아요

`db-0`은 사정이 달라요. 오른쪽 경우에 쿠버네티스가 노드 A에 새 `db-0`을 띄웠다고 해 볼게요. 아래 그림에서 디스크로 가는 화살표를 세어 보세요.

![가운데 빨간 디스크 data-db-0. 왼쪽 노드 A 새 db-0과 오른쪽 노드 B 옛 db-0에서 빨간 화살표 둘이 디스크로 가고 위에 빨간 글씨 둘이 씀.](img/30/k8s30-two.svg)
**그림 3.** 옛 `db-0`이 아직 돌고 있으면 디스크 하나에 데이터베이스 둘이 함께 써요.
{ .fig-cap }

같은 데이터 파일에 프로그램 둘이 서로 모른 채 쓰면 한쪽이 쓴 것을 다른 쪽이 덮어쓰고 파일이 망가져요. 그래서 StatefulSet은 같은 이름의 파드를 한 번에 많아야 하나만 띄워요. 옛 `db-0`이 정말 사라졌다는 확인이 오기 전에는 새 `db-0`을 만들지 않아요.[^force] 디스크도 같은 까닭으로 노드 B에서 떼지 못하고 기다려요. 디스크는 디스크 신청서(PVC)로 받아 노드에 붙인 것이에요([11편](11-persistent-volume.md)).

확인은 두 길로 와요. 하나는 노드 B가 돌아오는 거예요. 돌아온 kubelet이 지우는 중인 파드를 보고 컨테이너를 멈춘 다음 "멈췄어요"라고 알려요. 다른 하나는 사람이 노드 B가 꺼진 것을 눈으로 확인하고 쿠버네티스에 알려 주는 거예요.

```text
$ kubectl taint nodes node-b node.kubernetes.io/out-of-service=nodeshutdown:NoExecute
node/node-b tainted
```

`out-of-service` 테인트는 "이 노드는 확실히 멈췄어요"라는 뜻이에요. 쿠버네티스는 그 말을 믿고 노드 B의 파드를 바로 지우고 디스크도 떼어 내요. 그러면 StatefulSet이 새 `db-0`을 띄우고 디스크 `data-db-0`은 그 파드를 따라 다른 노드로 가요.[^shutdown] 어느 길이든 먼저 노드 B가 정말 꺼졌는지 사람이 확인해야 해요. 선만 끊긴 노드에 이 표시를 붙이면 그림 3이 그대로 일어나요.

파드 종류마다 노드 고장 때 하는 일을 모으면 이래요.

```text
Deployment 파드        기본 설정에서는 300초 뒤 다른 노드에 새로 떠요
StatefulSet 파드       노드가 돌아오거나 사람이 확인할 때까지 기다려요
DaemonSet 파드         그 노드에 남아요 (내보내지지 않아요)
컨트롤러 없는 파드      내보내지고 아무도 다시 만들지 않아요
```

DaemonSet은 노드마다 하나씩 띄우는 파드예요([28편](28-daemonset.md)). 그 노드를 위한 파드라서 `unreachable` 표시를 시간 제한 없이 견뎌요.[^ds]

## 정리

노드의 kubelet은 API 서버에 하트비트를 적어요. 신호가 정해 둔 시간 동안 끊기면 노드 컨트롤러가 노드를 Unknown으로 바꾸고 그 노드의 파드를 Service 주소 목록에서 빼요. 노드에는 `unreachable` 테인트가 붙고 파드는 정해 둔 시간(기본 300초)까지 견디다가 내보내져요. Deployment는 다른 노드에 새 파드를 채워요. 쿠버네티스는 신호가 없는 노드가 꺼졌는지 선만 끊겼는지 가리지 못해요. 그래서 같은 이름을 하나만 띄워야 하는 StatefulSet 파드와 그 디스크는 노드가 돌아오거나 사람이 멈춘 것을 확인해 줄 때까지 옮기지 않아요.

이 편으로 쿠버네티스 갈래를 마쳐요. [1편](01-container.md)에서 컨테이너는 칸막이와 사용량 한도를 씌운 보통 프로세스였어요. [7편](07-reconcile-loop.md)에서 쿠버네티스는 원하는 상태를 적어 두면 컨트롤러가 계속 맞추는 방식으로 움직였어요. 그 위에 Service와 네트워크, 예약과 한도, 디스크, 비밀과 권한이 하나씩 얹혔어요. [29편](29-api-server-etcd.md)과 이 편은 그 모든 상태가 etcd에 모이고 노드가 죽어도 쿠버네티스가 적어 둔 상태로 되돌리려 한다는 이야기였어요.

### 새로 나온 말

- **하트비트**(heartbeat): 노드가 정해 둔 간격마다 보내는 "살아 있어요" 신호. 노드 B의 kubelet이 보내던 신호가 끊기자 노드 B가 Unknown이 됐어요.
- **내보내기**(eviction): 노드에서 파드를 지워 쫓아내는 일. `unreachable` 테인트가 붙고 정해 둔 시간(기본 300초)이 지나 노드 B의 파드가 내보내졌어요.

[^beat]: 쿠버네티스 문서 "Nodes"의 Heartbeats 절. kubelet은 노드 상태와 Lease라는 물건을 고쳐서 살아 있음을 알려요. 신호가 없을 때 Unknown으로 바꾸기까지 기다리는 시간은 `node-monitor-grace-period` 설정으로 정하고 기본값은 버전에 따라 달라요. <https://kubernetes.io/docs/concepts/architecture/nodes/#heartbeats>
[^node]: 쿠버네티스 문서 "Nodes"의 Node controller 절. 노드 컨트롤러는 노드 상태를 살피고 닿을 수 없는 노드의 파드를 다뤄요. <https://kubernetes.io/docs/concepts/architecture/nodes/#node-controller>
[^taint]: 쿠버네티스 문서 "Taints and Tolerations"의 Taint based Evictions 절. 노드 컨트롤러가 `unreachable`과 `not-ready` 표시를 붙이고 승인 제어(DefaultTolerationSeconds)가 파드마다 `tolerationSeconds=300`을 채워 넣어요. 파드에 직접 적으면 그 값을 써요. <https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/#taint-based-evictions>
[^term]: 쿠버네티스 문서 "Pod Lifecycle"의 Termination of Pods 절. <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination>
[^force]: 쿠버네티스 문서 "Force Delete StatefulSet Pods". 닿을 수 없는 노드의 파드는 저절로 지워지지 않고 Terminating이나 Unknown으로 남아요. StatefulSet은 같은 이름의 파드를 많아야 하나만 띄우기 때문에 강제 삭제는 노드가 정말 멈췄을 때만 하라고 적어요. <https://kubernetes.io/docs/tasks/run-application/force-delete-stateful-set-pod/>
[^shutdown]: 쿠버네티스 문서 "Node Shutdowns"의 Non-graceful node shutdown 절. `out-of-service` 표시를 붙이면 맞는 톨러레이션이 없는 파드를 강제로 지우고 디스크 떼기를 바로 해요. 표시를 붙이기 전에 노드가 정말 꺼졌는지 확인하라고 적어요. <https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/#non-graceful-node-shutdown>
[^ds]: 쿠버네티스 문서 "DaemonSet"의 Taints and tolerations 절. DaemonSet 파드에는 `unreachable`과 `not-ready` 표시를 시간 제한 없이 견디는 줄이 저절로 붙어요. <https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/#taints-and-tolerations>
