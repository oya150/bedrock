# requests와 limits: 예약과 한도

파드(함께 뜨는 컨테이너 묶음)를 띄울 때 매니페스트에 CPU와 메모리를 적어요. 매니페스트는 원하는 상태를 적은 문서예요([7편](07-reconcile-loop.md)). 칸이 둘이에요. `requests`와 `limits`예요. 둘 다 "얼마만큼"을 적는데 잘못 적으면 증상이 전혀 달라요. 노드가 한가한데 파드가 뜨지 않기도 하고 멀쩡하던 파드가 느려지거나 저절로 다시 시작하기도 해요.

이 편의 질문은 하나예요. **예약(requests)과 한도(limits)는 무엇이 다를까요?** 답을 미리 말하면 예약은 파드를 놓을 노드를 고를 때 쓰는 약속이에요. 한도는 넘으면 막히는 벽이에요. CPU 한도를 넘으면 느려지고 메모리 한도를 넘으면 프로세스가 끝나요.

!!! abstract "이 글에서 알게 되는 것"
    1. 새 파드를 놓을 노드는 실제 사용량 대신 예약의 합으로 골라요. 그래서 한가한 노드에도 자리가 없을 수 있어요.
    2. 노드에 남는 CPU가 있으면 예약보다 더 써요. 여럿이 다투면 예약한 크기에 맞춰 나눠요.
    3. CPU 한도를 넘으면 다음 차례까지 기다려서 느려지고 메모리 한도를 넘으면 커널이 프로세스를 끝내요.

## 1. 두 칸에 CPU와 메모리를 적어요

예시는 웹 서버 파드 `web` 하나예요. 매니페스트의 `resources` 아래에 두 칸을 적어요.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  containers:
  - name: web
    image: nginx:1.25
    resources:
      requests:          # 예약
        cpu: 500m
        memory: 256Mi
      limits:            # 한도
        cpu: "1"
        memory: 512Mi
```

`cpu: "1"`은 CPU 코어 하나만큼이고 `500m`은 그 절반이에요.[^cpu] `256Mi`는 메모리 256메비바이트예요. **requests**는 "적어도 이만큼은 쓸 수 있게 자리를 맡아 달라"는 예약이에요. **limits**는 "이보다 더는 못 쓰게 막아 달라"는 한도예요. 두 값은 쓰이는 때가 달라요. 예약은 파드가 뜨기 전에 쓰이고 한도는 파드가 도는 동안 쓰여요.

## 2. 노드는 실제 사용량 대신 예약의 합으로 골라요

새 파드를 어느 노드(파드가 올라가는 컴퓨터 한 대)에 놓을지는 스케줄러가 정해요. 스케줄러는 새 파드를 놓을 노드를 고르는 쿠버네티스의 부품이에요([22편](22-scheduler.md)). 노드 A와 B가 저마다 파드에 CPU 4개를 내줄 수 있다고 해 볼게요. 아래 그림에서 위 막대는 이미 뜬 파드들이 예약한 합이고 아래 막대는 지금 실제로 쓰는 양이에요.

![노드 A와 노드 B. 노드마다 CPU 0부터 4까지 눈금 막대 둘. 위 막대 예약은 A 3.8, B 3.6까지 찼고 남은 끝이 빨간 테두리에 빨간 글씨 0.2, 0.4. 아래 막대 사용은 A 1.2, B 0.9. 오른쪽 빨간 카드 web 예약 0.5, 아래 빨간 Pending.](img/10/k8s10-reserve.svg)
**그림 1.** 두 노드 모두 실제로는 CPU를 반도 안 쓰는데 예약 막대에 남은 자리가 0.5보다 작아요.
{ .fig-cap }

`web`은 0.5를 예약해야 하는데 A에는 0.2, B에는 0.4가 남았어요. 그래서 `web`은 놓일 곳이 없어요. 스케줄러가 하는 일을 파이썬으로 흉내 내면 이래요.

```python
nodes = {"A": 4.0, "B": 4.0}       # 노드마다 파드에 내줄 수 있는 CPU
requested = {"A": 3.8, "B": 3.6}   # 이미 뜬 파드들이 예약한 CPU의 합
used = {"A": 1.2, "B": 0.9}        # 지금 실제로 쓰는 CPU (스케줄러는 안 봐요)

def fits(cpu):
    return [n for n in nodes if requested[n] + cpu <= nodes[n]]

print(fits(0.5))   # []
print(fits(0.2))   # ['A', 'B']
```

`used`는 계산에 한 번도 나오지 않아요.[^sched] 파드는 놓일 노드를 기다리며 `Pending`에 머물고 까닭은 `kubectl describe pod web`의 이벤트에 남아요. 예를 들면 이래요.

```text
Events:
  Type     Reason            From               Message
  Warning  FailedScheduling  default-scheduler  0/2 nodes are available: 2 Insufficient cpu.
```

왜 실제 사용량을 보지 않을까요? 식당 예약석을 떠올려 보세요. 예약한 사람이 아직 안 왔어도 그 자리는 다른 사람에게 내주지 않아요. 지금 한가한 파드도 곧 바빠질 수 있으니 그때 예약한 만큼은 꼭 쓸 수 있게 자리를 비워 두는 거예요. 그래서 예약을 실제보다 크게 적으면 노드가 놀아도 파드가 들어가지 못해요.

## 3. 남는 CPU는 예약보다 더 쓰고 다투면 예약에 맞춰 나눠요

예약은 자리를 맡는 약속이에요. 그만큼만 쓰라는 뜻은 없어요. `web`이 노드 A에 떴고 노드에 노는 CPU가 있다면 `web`은 예약한 0.5보다 더 써도 돼요.[^over]

옆 파드도 바빠지면 어떻게 될까요? `web`이 0.5, 옆 파드 `batch`가 1.5를 예약했고 둘 다 CPU를 더 달라고 한다고 해 볼게요. 이때 커널(운영체제의 중심, [운영체제 2편](../os/02-kernel-syscall.md))은 예약을 무게로 써서 CPU 시간을 1 대 3으로 나눠 줘요.[^weight] 예약은 붐빌 때 받을 몫도 지켜 줘요.

그럼 노드에 CPU가 아주 많이 남으면 `web`은 끝없이 더 쓸 수 있을까요? 여기서 한도가 나서요.

## 4. CPU 한도를 넘으면 다음 차례까지 기다려요

한도를 지키는 건 cgroup이에요. cgroup은 프로세스 묶음마다 쓸 수 있는 양을 정해 두는 커널 기능이에요([1편](01-container.md)). CPU 한도는 짧은 기간마다 쓴 양을 세는 방식으로 지켜요. 기본 설정에서 기간은 0.1초이고 한도가 1이면 한 기간에 CPU 시간을 0.1초까지 쓸 수 있어요.[^throttle]

`web`에 요청 넷이 한꺼번에 들어와서 CPU 시간이 0.4초어치 필요하다고 해 볼게요. CPU가 넉넉하면 코어 넷이 나눠서 첫 기간에 끝내요. 한도가 1이면 어떻게 될까요? 아래 그림에서 아래 줄의 빨간 칸을 보세요.

![시간 0초부터 0.4초까지 0.1초 기간 넷. 위 줄 한도 없음: 첫 기간에 요청 1, 2, 3, 4가 모두 들어 있고 오른쪽 0.1초. 아래 빨간 줄 한도 1: 기간마다 요청 하나씩 1, 2, 3, 4가 들어 있고 둘째부터 넷째 기간 앞쪽에 빨간 기다림. 오른쪽 빨간 0.4초.](img/10/k8s10-throttle.svg)
**그림 2.** 한도 1에서는 한 기간에 요청 하나만큼만 처리하고 나머지는 다음 기간을 기다려서 0.4초 걸려요.
{ .fig-cap }

흉내 내 보면 넉 배가 걸려요.

```python
def run(work, limit, period=0.1):
    t = 0.0
    while work > 1e-9:
        work -= min(work, limit * period)   # 한 기간에 쓸 수 있는 CPU 시간은 limit × 0.1초
        t += period
    return round(t, 1)

print(run(work=0.4, limit=4))   # 0.1
print(run(work=0.4, limit=1))   # 0.4
```

이렇게 한도에 걸린 컨테이너를 다음 기간까지 세워 두는 일을 스로틀(throttling)이라고 불러요. 프로그램은 죽지 않고 느려지기만 해요. 그래서 노드에 CPU가 남는데도 파드 응답이 느리다면 CPU 한도를 먼저 의심해요.

## 5. 메모리 한도를 넘으면 프로세스가 끝나요

메모리도 기다리게 하면 될까요? CPU 시간은 다음 기간으로 미룰 수 있어요. 메모리는 미룰 수 없어요. 이미 올린 값은 프로그램이 지금 쓰고 있어서 커널이 마음대로 비우면 그 값이 사라져요.

그래서 커널은 다른 길을 써요. 컨테이너가 메모리 한도 512Mi를 넘어서 더 달라고 해 볼게요. 그러면 커널의 OOM 킬러가 그 컨테이너 안의 프로세스(실행해서 메모리에 올라와 도는 프로그램)를 끝내요. OOM 킬러는 메모리가 끝내 모자랄 때 프로세스 하나를 골라 끝내는 커널의 부분이에요([운영체제 6편](../os/06-out-of-memory.md)). 한도 때문에 이렇게 끝나는 일을 쿠버네티스에서는 **OOM 킬**(OOMKilled)이라고 불러요.[^oom]

![왼쪽 web 상자 안에 메모리 네모 다섯, 넷째 뒤 빨간 세로 점선 512Mi, 다섯째 네모가 빨갛고 아래 빨간 한도를 넘음. 가운데 빨간 화살표 위 OOM 킬. 오른쪽 새 컨테이너 상자는 비어 있고 아래 다시 시작 1.](img/10/k8s10-oom.svg)
**그림 3.** 512Mi를 넘는 순간 프로세스가 끝나고 쿠버네티스가 빈 컨테이너로 다시 띄워요.
{ .fig-cap }

컨테이너의 첫 프로세스가 끝나면 쿠버네티스는 컨테이너를 다시 시작해요. 메모리에 들고 있던 값은 모두 사라져요. `kubectl get pod`의 `RESTARTS`가 오르고 `kubectl describe pod web`에는 까닭이 남아요. 예를 들면 이래요.

```text
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
    Restart Count:  1
```

되풀이해서 넘으면 다시 시작하는 간격이 점점 길어지고 상태가 `CrashLoopBackOff`로 보여요. CPU 한도는 넘어도 느려질 뿐이지만 메모리 한도는 넘으면 끝나요. 그래서 메모리 한도는 프로그램이 바쁠 때 쓰는 양보다 넉넉하게 잡아요.

??? info "심화: 노드 전체 메모리가 모자라면 누구부터 내보낼까요?"
    한도 안에서 쓰는 파드들도 예약보다는 더 쓸 수 있어서 노드 메모리가 통째로 바닥날 수 있어요. 그러면 노드마다 떠서 파드를 돌보는 프로그램(kubelet)이 파드 몇 개를 노드에서 내보내요.[^evict] 순서는 파드가 받은 등급을 따라요. CPU와 메모리 모두 예약과 한도를 같게 적으면 Guaranteed예요. 아무것도 안 적으면 BestEffort이고 그 사이는 Burstable이에요.[^qos] 예약보다 더 쓰는 파드와 BestEffort가 먼저 나가고 Guaranteed가 맨 나중이에요.

    한도만 적고 예약을 비우면 쿠버네티스는 한도 값을 예약에도 써요.[^copy] 그리고 노드는 운영체제와 쿠버네티스 자신이 쓸 몫을 떼고 남은 양(할당 가능량, Allocatable)만 파드에 내줘요.[^alloc] 그림 1의 "CPU 4개"가 이 남은 양이에요.

## 정리

requests는 노드를 고를 때 쓰는 예약이에요. 스케줄러는 노드마다 예약의 합만 세서 실제로 한가한 노드에도 자리가 없을 수 있어요. 노드에 CPU가 남으면 예약보다 더 쓰고 여럿이 다투면 예약한 크기에 맞춰 나눠요.

limits는 넘으면 막히는 한도예요. CPU는 다음 기간까지 기다리느라 느려지고 메모리는 OOM 킬러가 프로세스를 끝내서 컨테이너가 다시 시작해요. 그래서 예약은 바쁠 때 쓰는 양에 맞추고 메모리 한도는 그보다 넉넉하게 적어요.

메모리가 사라지면 그 안의 값도 사라졌어요. 디스크에 쓴 파일도 컨테이너가 다시 뜨면 사라져요. 다음 편에서는 이 물음을 다뤄요. 파드는 사라지는데 데이터는 어디에 둘까요?

### 새로 나온 말

- **requests**: 노드를 고를 때 쓰는 예약. `web`은 CPU 0.5를 예약했는데 남은 자리가 0.2, 0.4뿐이라 `Pending`에 머물렀어요.
- **limits**: 넘으면 막히는 한도. CPU 한도 1에서 요청 넷이 0.4초 걸렸어요.
- **OOM 킬**(OOMKilled): 메모리 한도를 넘은 컨테이너의 프로세스를 커널이 끝내는 일. `web`이 512Mi를 넘자 다시 시작했어요.

[^cpu]: 쿠버네티스에서 CPU 1은 물리 코어 하나, 가상 머신이라면 가상 코어 하나예요. `0.5`나 `500m`처럼 나눠 적을 수 있어요. <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#meaning-of-cpu>
[^sched]: 노드의 실제 사용량이 낮아도 예약의 합이 노드 용량을 넘으면 스케줄러는 그 노드에 파드를 놓지 않아요. <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#how-pods-with-resource-requests-are-scheduled>
[^over]: 노드에 남는 자원이 있으면 컨테이너는 requests보다 더 쓸 수 있어요. <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#requests-and-limits>
[^weight]: CPU requests는 보통 무게로 쓰여서 CPU를 다툴 때 requests가 큰 쪽이 CPU 시간을 더 받아요. <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#how-kubernetes-applies-resource-requests-and-limits>
[^throttle]: CPU limits는 정해 둔 기간마다 쓴 양을 세고 넘으면 다음 기간까지 기다리게 하는 방식으로 지켜져요. 같은 문서 같은 절.
[^oom]: 컨테이너가 메모리 한도보다 더 받으려 하면 커널의 메모리 부족 처리가 보통 그 컨테이너 안에서 메모리를 받으려던 프로세스를 끝내요. 그 프로세스가 컨테이너의 첫 프로세스이고 다시 시작하도록 되어 있으면 쿠버네티스가 컨테이너를 다시 시작해요. 같은 문서 같은 절, <https://kubernetes.io/docs/tasks/configure-pod-container/assign-memory-resource/>
[^evict]: <https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/>
[^qos]: <https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/>
[^copy]: <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#requests-and-limits>
[^alloc]: <https://kubernetes.io/docs/tasks/administer-cluster/reserve-compute-resources/#node-allocatable>
