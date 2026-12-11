# 스케줄러: 파드가 뜰 노드 고르기

데이터베이스 파드 `db`를 띄웠더니 디스크에 쓰는 일이 눈에 띄게 느려요. 살펴보니 `db`가 느린 디스크를 단 노드에 떠 있어요. 매니페스트(원하는 상태를 적은 문서)에 노드 이름을 적은 적은 없어요. 쿠버네티스가 그 노드를 골랐어요.

이 편의 질문은 하나예요. **새 파드가 뜰 노드는 어떻게 정해지고 그 결정을 바꾸려면 무엇을 적어야 할까요?** 답을 미리 말하면 스케줄러가 갈 수 없는 노드를 거르고 남은 노드에 점수를 매겨서 골라요. 파드 쪽에서는 nodeSelector로 노드를 고르고 노드 쪽에서는 테인트로 파드를 밀어내요.

!!! abstract "이 글에서 알게 되는 것"
    1. 새 파드를 놓을 노드를 고르는 부품(스케줄러)은 갈 수 없는 노드를 먼저 거르고 남은 노드에 점수를 매겨요. 디스크 종류처럼 아무도 적어 주지 않은 것은 몰라요.
    2. 노드에 이름표(라벨)를 붙이고 파드에 "이 라벨이 붙은 노드에만"이라고 적으면(nodeSelector) 파드가 노드를 골라요.
    3. 노드에 파드를 밀어내는 표시(테인트)를 붙이면 그 표시를 견딘다고 적은(톨러레이션) 파드만 들어가요. 견딘다는 건 들어가도 된다는 허락일 뿐이라서 전용 노드를 만들 때는 nodeSelector와 함께 써요.

## 1. 스케줄러는 거르고 점수를 매겨서 노드를 골라요

예시 노드는 셋이에요. 노드는 파드가 올라가는 컴퓨터 한 대예요. 노드 A와 B에는 빠른 디스크(SSD)가, 노드 C에는 느린 디스크(HDD)가 달려 있어요. `db`는 CPU 1.5개를 예약해요. 예약(requests)은 노드를 고를 때 쓰는 약속이라서 남은 예약 자리가 1.5보다 작은 노드에는 `db`가 들어가지 못해요([10편](10-requests-limits.md)).

새 파드를 놓을 노드를 고르는 쿠버네티스 부품을 스케줄러(kube-scheduler)라고 해요. 스케줄러는 두 단계로 골라요.[^sched] 먼저 파드가 아예 갈 수 없는 노드를 걸러 내요(filtering). 그다음 남은 노드에 점수를 매기고(scoring) 점수가 가장 높은 노드를 골라요. 점수 기준은 여럿인데 기본 설정에서는 예약이 덜 찬 노드가 높은 점수를 받아요.[^score] 파이썬으로 흉내 내 볼게요.

```python
free = {"A": 1.0, "B": 2.0, "C": 3.0}         # 노드마다 남은 CPU 예약 자리

def schedule(cpu):
    fit = [n for n in free if free[n] >= cpu]  # 거르기: 자리가 모자란 노드를 뺌
    if not fit:
        return "Pending"                       # 갈 곳이 없으면 기다림
    return max(fit, key=lambda n: free[n] - cpu)   # 점수: 놓고 나서 많이 남는 노드

print(schedule(1.5))    # C
```

아래 표에서 노드 C 열을 보세요.

![표. 열은 노드 A, B, C. 디스크 줄 SSD, SSD, 빨간 HDD. 남은 CPU 줄 1.0, 2.0, 3.0. 거르기 줄 ✗, ✓, ✓. 점수 줄 빈칸, 0.5, 빨간 1.5. 오른쪽 빨간 글씨 → C. 노드 A 열은 흐리다.](img/22/k8s22-filter-score.svg)
**그림 1.** A는 자리가 모자라 걸러지고 B와 C 가운데 더 한가한 C가 뽑혔어요.
{ .fig-cap }

C가 뽑힌 까닭은 가장 한가해서예요. 스케줄러는 C의 디스크가 느리다는 걸 몰라요. 아무도 적어 주지 않았거든요. 스케줄러는 노드가 알린 자리 수와 노드에 붙은 이름표처럼 적혀 있는 것만 보고 골라요.

스케줄러는 고르기만 해요. 고른 노드 이름을 파드의 `nodeName` 칸에 적으면 그 노드의 kubelet(노드마다 떠서 파드를 띄우고 돌보는 프로그램)이 보고 컨테이너를 띄워요.[^bind] 그러니 `db`를 다른 노드로 보내려면 스케줄러가 C를 거르도록 조건을 적어 줘야 해요.

## 2. 파드는 nodeSelector로 노드를 골라요

스케줄러에게 디스크 종류를 알려 주려면 노드에 라벨을 붙여요. 라벨은 이름과 값으로 된 이름표예요([9편](09-service.md)). 파드에 붙이던 이 이름표를 노드에도 붙일 수 있어요.

```bash
kubectl label nodes node-a node-b disk=ssd
kubectl label nodes node-c disk=hdd
```

그리고 `db`의 매니페스트에 "`disk=ssd` 라벨이 붙은 노드에만 놓아 달라"고 적어요.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: db
spec:
  nodeSelector:
    disk: ssd              # 이 라벨이 붙은 노드에만
  containers:
  - name: db
    image: postgres:16
    resources:
      requests:
        cpu: "1.5"
```

이 칸을 **nodeSelector**라고 해요.[^nodesel] 적어 둔 라벨이 모두 붙은 노드만 거르기를 통과해요. 그림 1과 같은 표에 라벨 줄을 더했어요. 노드 C 열의 빨간 ✗를 보세요.

![그림 1과 같은 표. 첫 줄이 disk=ssd이고 ✓, ✓, 빨간 ✗. 남은 CPU 1.0, 2.0, 3.0. 거르기 ✗, ✓, 빨간 ✗. 점수 빈칸, 빨간 0.5, 빈칸. 오른쪽 빨간 → B.](img/22/k8s22-selector.svg)
**그림 2.** C는 라벨이 맞지 않아 점수를 받기 전에 빠지고 B가 뽑혔어요.
{ .fig-cap }

C는 가장 한가한데도 후보에서 사라졌어요. 거르기에는 "되도록"이 없어요. 되도록 SSD로 보내되 없으면 아무 데나 놓고 싶다면 노드 어피니티(node affinity)를 써요. 점수만 더 주는 조건을 적을 수 있어요.[^nodesel]

## 3. 노드는 테인트로 파드를 밀어내요

이제 `db`는 B에 떠요. 그런데 웹 서버 파드 `web` 같은 다른 파드도 B에 자리가 남으면 B로 와요. 그러다 B가 차면 `db`를 다시 띄울 때 들어갈 자리가 없어요. 그래서 B를 `db` 전용으로 두려고 해요.

nodeSelector는 파드가 노드를 고르는 칸이라서 다른 파드가 B로 오는 걸 막지 못해요. 막으려면 노드 쪽에 표시를 해요. 문에 붙은 "관계자 외 출입 금지" 팻말을 떠올려 보세요. 팻말이 붙은 방에는 출입증이 있는 사람만 들어가요. 쿠버네티스에서 팻말은 테인트이고 출입증은 톨러레이션이에요.

```bash
kubectl taint nodes node-b dedicated=db:NoSchedule
```

노드에 붙여 파드를 밀어내는 이 표시를 **테인트**(taint)라고 해요.[^taint] `dedicated=db`는 표시의 이름과 값이고 `NoSchedule`은 효과예요. "이 테인트를 견디지 못하는 파드는 이 노드에 새로 놓지 않는다"는 뜻이에요. 이미 떠 있는 파드는 쫓아내지 않아요.

아래 그림에서 노드 B 앞의 두 ✗를 보세요.

![왼쪽 위 web 파드, 아래 db 파드(nodeSelector: disk=ssd). 두 파드에서 오른쪽 노드 B로 화살표가 가고 끝에 빨간 ✗. 노드 B 안에 빨간 상자 테인트 dedicated=db:NoSchedule. web 아래 → 노드 C, db 아래 빨간 → Pending.](img/22/k8s22-taint.svg)
**그림 3.** 테인트를 견디지 못하는 `web`은 C로 가고 `db`도 B에서 걸러져 놓일 곳이 없어요.
{ .fig-cap }

`web`이 B를 피한 건 바라던 대로예요. 그런데 `db`를 다시 띄우면 `db`도 걸러져요. `db`도 이 테인트를 견딘다고 적지 않았거든요. A는 자리가 모자라고 C는 라벨이 안 맞으니 `db`는 갈 노드가 없어요. 파드는 놓일 노드를 찾지 못한 상태인 `Pending`에 머물고 스케줄러는 그 까닭을 파드의 이벤트에 남겨요.

```text
$ kubectl describe pod db
...
Events:
  Type     Reason            From               Message
  Warning  FailedScheduling  default-scheduler  0/3 nodes are available: 1 Insufficient cpu, 1 node(s) didn't match Pod's node affinity/selector, 1 node(s) had untolerated taint {dedicated: db}.
```

노드 셋 가운데 놓을 수 있는 노드가 0대이고 한 대씩 CPU 부족, nodeSelector 불일치, 견디지 못한 테인트 때문이라는 말이에요. 문장의 꼴은 버전마다 조금 달라요. 스케줄러는 `Pending`인 파드를 잊지 않고 노드 사정이 바뀔 때마다 다시 골라요.

## 4. 톨러레이션은 들어가도 된다는 허락일 뿐이에요

`db`에 출입증을 달아 줄 차례예요. 매니페스트에 이 테인트를 견딘다고 적어요.

```yaml
spec:
  nodeSelector:
    disk: ssd
  tolerations:
  - key: dedicated         # 이름과 값과 효과가 테인트와 맞아야 해요
    operator: Equal
    value: db
    effect: NoSchedule
```

파드가 어떤 테인트를 견딘다고 적는 이 칸을 **톨러레이션**(toleration)이라고 해요. 거르기에 조건이 하나 더 붙어요. 노드의 테인트를 파드가 모두 견뎌야 통과해요.

```python
labels = {"A": {"disk": "ssd"}, "B": {"disk": "ssd"}, "C": {"disk": "hdd"}}
taints = {"A": [], "B": ["dedicated=db"], "C": []}

def passes(n, cpu, selector, tolerations):
    return (free[n] >= cpu
            and selector.items() <= labels[n].items()        # nodeSelector
            and all(t in tolerations for t in taints[n]))    # 테인트를 모두 견디는가

print([n for n in free if passes(n, 1.5, {"disk": "ssd"}, ["dedicated=db"])])  # ['B']
print([n for n in free if passes(n, 1.5, {}, ["dedicated=db"])])               # ['B', 'C']
```

첫 줄처럼 nodeSelector와 톨러레이션을 함께 적으면 B만 남아요. 둘째 줄은 톨러레이션만 적은 경우예요. B와 C가 모두 통과하고 점수는 더 한가한 C가 높아요. 아래 그림에서 두 칸의 빨간 칸을 비교해 보세요.

![두 칸. 왼쪽 톨러레이션만: 노드 A ✗(흐림), 노드 B ✓, 노드 C 빨간 ✓, 아래 빨간 → C와 HDD. 오른쪽 톨러레이션 + nodeSelector: 노드 A ✗, 노드 B 빨간 ✓, 노드 C ✗, 아래 빨간 → B와 SSD.](img/22/k8s22-taint-both.svg)
**그림 4.** 톨러레이션만 적은 `db`는 다시 느린 C로 가고 nodeSelector를 더해야 B 하나로 좁혀져요.
{ .fig-cap }

톨러레이션은 테인트가 붙은 노드에 들어가도 된다는 허락이에요. 그 노드로 가라는 말은 없어요.[^taint] 그래서 전용 노드를 만들 때는 둘을 함께 써요. 테인트는 다른 파드를 막고 nodeSelector는 `db`를 끌어와요. B에 `dedicated=db` 라벨도 붙이고 nodeSelector에 그 라벨을 적으면 A에 자리가 나도 `db`는 B로만 가요.

??? info "심화: NoExecute는 떠 있는 파드도 내보내요"
    노드가 고장 났을 때 그 노드의 파드가 어떻게 옮겨 가는지 궁금할 때 보는 칸이에요.

    테인트의 효과는 셋이에요.[^taint] `NoSchedule`은 새로 놓는 것만 막아요. `PreferNoSchedule`은 되도록 피하고 갈 곳이 없으면 놓아요. `NoExecute`는 새로 놓는 것도 막고 이미 떠 있는 파드 가운데 견디지 못하는 파드를 노드에서 내보내요. 톨러레이션에 `tolerationSeconds`를 적으면 그 시간만큼만 견디다 나가요.

    쿠버네티스는 노드에서 소식이 끊기면 그 노드에 `NoExecute` 테인트를 스스로 붙여요. 그래서 파드들은 정해 둔 시간을 견딘 다음 노드에서 내보내져요. 이 과정은 [30편](30-node-failure.md)에서 다뤄요.

## 정리

`db`가 느린 노드 C에 뜬 까닭은 스케줄러가 디스크 종류를 몰랐기 때문이에요. 스케줄러는 갈 수 없는 노드를 거르고 남은 노드에 점수를 매겨서 가장 높은 노드를 골라요. 고른 이름을 파드에 적으면 그 노드의 kubelet이 파드를 띄워요. 스케줄러는 적혀 있는 것만 보니 결정을 바꾸려면 조건을 적어 줘야 해요.

파드 쪽 조건은 nodeSelector예요. 노드에 라벨을 붙이고 파드에 그 라벨을 적으면 맞지 않는 노드는 걸러져요. 노드 쪽 조건은 테인트예요. 테인트가 붙은 노드에는 톨러레이션으로 견딘다고 적은 파드만 들어가요. 톨러레이션은 허락일 뿐이라서 전용 노드를 만들 때는 테인트와 nodeSelector를 함께 써요. 맞는 노드가 하나도 없으면 파드는 `Pending`으로 기다리고 까닭을 이벤트에 남겨요.

노드에 뜬 파드는 이제 일을 시작해요. 다음 편의 질문이에요. 프로세스는 떠 있는데 요청에 답하지 못하는 컨테이너를 쿠버네티스는 어떻게 알아챌까요?

### 새로 나온 말

- **nodeSelector**: 파드가 라벨로 노드를 고르는 칸. `db`는 `disk: ssd`를 적어 HDD 노드 C를 피했어요.
- **테인트**(taint): 노드에 붙여 파드를 밀어내는 표시. 노드 B의 `dedicated=db:NoSchedule`은 견디지 못하는 `web`을 막았어요.
- **톨러레이션**(toleration): 파드가 어떤 테인트를 견딘다고 적는 칸. 들어가도 된다는 허락일 뿐이라서 톨러레이션만 적은 `db`는 C로 갔어요.

[^sched]: 공식 문서는 kube-scheduler가 노드를 고르는 일을 거르기(filtering)와 점수 매기기(scoring) 두 단계로 적어요. 점수가 같은 노드가 여럿이면 그중 하나를 무작위로 골라요. <https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/>
[^score]: 점수 기준은 설정으로 바꿀 수 있어요. 예약이 덜 찬 노드에 점수를 더 주는 방식이 기본이고 꽉 찬 노드부터 채우는 방식도 있어요. 이 편의 흉내 코드는 그 가운데 하나만 단순하게 옮겼어요. <https://kubernetes.io/docs/concepts/scheduling-eviction/resource-bin-packing/>
[^bind]: 고른 노드를 API 서버에 알리는 이 일을 바인딩(binding)이라고 해요. 같은 kube-scheduler 문서에 있어요.
[^nodesel]: nodeSelector와 노드 어피니티는 같은 문서에 있어요. <https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/>
[^taint]: 테인트의 세 효과, 톨러레이션을 맞추는 규칙, `tolerationSeconds`가 이 문서에 있어요. 문서는 톨러레이션이 테인트가 있는 노드에 놓이는 것을 허락할 뿐 그 노드에 놓인다고 보장하지는 않는다고 적어요. <https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/>
