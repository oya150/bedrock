# HPA: 바쁠 때 파드 늘리기

웹 서버 파드가 셋 떠 있는데 낮에 요청이 몰리면 CPU를 거의 다 써서 응답이 느려져요. Deployment의 `replicas`를 5로 고치면 풀리지만 바쁠 때마다 사람이 고치고 한가해지면 되돌릴 수는 없어요. 몇 개로 늘려야 알맞은지도 사람이 눈대중으로 정하게 돼요.

이 편의 질문은 하나예요. **파드가 바빠지면 쿠버네티스는 파드를 몇 개로 늘릴지 어떻게 정할까요?** 답을 미리 말하면 파드가 예약한 CPU 가운데 얼마를 쓰는지로 바쁜 정도를 재고 목표에 맞는 파드 수를 계산해요. 그리고 Deployment의 `replicas`만 고쳐요.

!!! abstract "이 글에서 알게 되는 것"
    1. 바쁜 정도는 파드가 예약한 CPU 가운데 실제로 쓰는 몫(사용률)으로 재요.
    2. 새 파드 수는 "지금 파드 수 × 지금 사용률 ÷ 목표 사용률"을 올림한 값이에요. 이 일을 맡는 부품(HPA)은 Deployment의 `replicas`만 고치고 파드는 Deployment가 만들어요.
    3. 늘릴 때는 바로 늘리고 줄일 때는 몇 분 지켜본 다음 줄여요. 예약을 잘못 적으면 바쁜 정도도 잘못 재요.

## 1. 바쁜 정도는 예약한 CPU 가운데 쓰는 몫으로 재요

예시는 Deployment `web`이 띄운 웹 서버 파드 셋이에요. 이미지는 `nginx:1.25`이고 파드마다 CPU를 `500m`(코어 반 개) 예약했어요. 예약은 매니페스트의 `requests` 칸에 적는 값이고 노드를 고를 때 쓰는 약속이에요([10편](10-requests-limits.md)). 요청이 몰리자 파드마다 CPU를 `450m`씩 써요.

"바쁘다"를 숫자 하나로 말하려면 무엇으로 나눌까요? 쿠버네티스는 예약으로 나눠요. 450을 500으로 나누면 0.9, 곧 90%예요. 이렇게 예약한 CPU 가운데 실제로 쓰는 몫을 **사용률**(utilization)이라고 해요.

목표는 60%로 잡았어요. 남은 40%는 요청이 갑자기 더 몰릴 때를 위한 여유예요. 아래 그림에서 막대와 빨간 점선을 함께 보세요.

![web 파드 셋의 막대. 막대마다 높이는 예약 500m이고 그 안에 사용 450m이 빨갛게 차 있다. 막대 위에 빨간 90%. 막대를 가로지르는 빨간 점선 목표 60%.](img/26/k8s26-busy.svg)
**그림 1.** 파드 셋이 모두 예약의 90%를 써서 목표 60%를 넘었어요.
{ .fig-cap }

예약으로 나누는 까닭이 있어요. 예약은 그 파드가 바쁠 때 쓸 거라고 적어 둔 양이에요. 그래서 "예약 대비 몇 %"는 노드 크기와 상관없이 파드가 자기 몫에 얼마나 가까이 왔는지를 말해 줘요.

## 2. 목표 사용률에 맞춰 파드 수를 계산해요

이제 몇 개로 늘릴지 계산해요. 파드 셋이 함께 하는 일은 `450m`씩 세 번, 모두 `1350m`이에요. 파드 하나가 목표 60%로 일하면 `300m`만큼 해요. 1350을 300으로 나누면 4.5예요. 파드를 반 개만 띄울 수는 없으니 올림해서 5개예요.

같은 값을 사용률로 바로 구할 수도 있어요. 쿠버네티스 문서에 적힌 식도 이 꼴이에요.[^algo]

```python
import math

def desired(current, utilization, target):
    return math.ceil(current * utilization / target)   # ceil은 올림

print(desired(3, 90, 60))   # 5
```

파드가 다섯이 되면 `1350m`을 다섯이 나눠서 하나에 `270m`, 곧 54%예요. 목표 60%와 조금 다르지만 더 고치지 않아요. 목표와 아주 조금 다를 때는 그냥 두도록 정해져 있어요.[^tol] 작은 차이마다 파드를 넣었다 뺐다 하면 흔들리기만 하니까요.

이렇게 사용률을 보고 파드 수를 맞추는 쿠버네티스의 부품을 **HPA**(HorizontalPodAutoscaler)라고 해요. 파드 하나를 크게 키우지 않고 옆으로 더 늘어놓는다는 뜻에서 "가로(horizontal)"가 붙었어요.

## 3. HPA는 replicas만 고치고 파드는 Deployment가 만들어요

HPA도 매니페스트로 적어요.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web
spec:
  scaleTargetRef:            # 누구의 파드 수를 맞출지
    apiVersion: apps/v1
    kind: Deployment
    name: web
  minReplicas: 2             # 아래 끝
  maxReplicas: 10            # 위 끝
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 60   # 목표 사용률 60%
```

HPA는 파드를 직접 만들지 않아요. 아래 그림에서 빨간 화살표가 어디에 닿는지 보세요. 이 편에서 화살표는 "값을 넘겨준다"는 뜻이에요.

![왼쪽부터 네 상자가 화살표로 이어진다. 사용량 모으기 Metrics Server, 파드 수 계산 HPA, replicas 5 Deployment, 파드 만들기 Deployment 컨트롤러. HPA에서 Deployment로 가는 화살표와 replicas 상자가 빨갛다. 맨 오른쪽에서 맨 왼쪽으로 되돌아가는 회색 선과 되풀이.](img/26/k8s26-loop.svg)
**그림 2.** HPA는 사용량을 받아 파드 수를 계산하고 Deployment의 `replicas`만 고쳐요. 파드는 Deployment 컨트롤러가 만들어요.
{ .fig-cap }

노드마다 파드의 CPU 사용량을 모아 두는 프로그램이 있어요. 흔히 Metrics Server를 써요.[^metrics] HPA는 거기서 사용량을 받아 2절의 식으로 파드 수를 계산하고 Deployment의 `replicas`에 써요. 그다음은 컨트롤러(원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램, [7편](07-reconcile-loop.md))의 일이에요. 원하는 5개와 지금 3개를 비교해서 파드 둘을 더 만들어요. HPA도 정해진 간격마다 이 비교를 되풀이하는 컨트롤러예요.[^loop]

여기서 하나 조심할 게 있어요. `web`의 매니페스트에 `replicas: 3`을 적어 둔 채로 다시 `kubectl apply`하면 어떻게 될까요?

```text
HPA                           → replicas 5
kubectl apply -f web.yaml     → replicas 3   (파일에 적힌 3으로 돌아감)
HPA                           → replicas 5   (다음 비교에서 다시 올림)
```

바쁜 와중에 파드 둘이 내려갔다가 다시 떠요. 그래서 HPA에 맡긴 Deployment는 매니페스트에서 `replicas` 줄을 빼요.[^dep] 파드 수는 HPA 한 곳에서만 정해요.

## 4. 새 파드는 바로 요청을 받지 못해요

`replicas`가 5가 되면 파드 둘이 새로 생겨요. 그런데 그 순간부터 요청을 받지는 않아요. 예를 들면 잠깐 이렇게 보여요.

```text
$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
web-6f7b9c8d4-2kx9p    1/1     Running   0          2h
web-6f7b9c8d4-7mq4r    1/1     Running   0          2h
web-6f7b9c8d4-c8vzn    1/1     Running   0          2h
web-6f7b9c8d4-h5wtd    0/1     Running   0          8s
web-6f7b9c8d4-r3jkf    0/1     Pending   0          8s
```

`h5wtd`는 노드에 올랐지만 `READY`가 `0/1`이에요. 프로그램이 뜨고 준비를 마쳐야 요청을 받아요. 준비됐는지는 readiness 프로브(컨테이너에게 요청을 받을 준비가 됐는지 묻는 일, [23편](23-probes.md))가 확인해요.

`r3jkf`는 아직 노드에 오르지도 못했어요. 스케줄러(새 파드를 놓을 노드를 고르는 부품, [22편](22-scheduler.md))는 노드마다 예약의 합으로 자리를 봐요. 모든 노드의 예약이 꽉 찼으면 놓을 곳이 없어 `Pending`으로 기다려요. HPA는 파드 수만 늘리고 노드는 늘리지 않아요. 노드까지 늘리려면 노드 수를 맞추는 도구를 따로 써요.[^ca]

그래서 HPA는 요청이 몰리기 시작하고 조금 지나서야 효과를 내요. 목표 사용률을 100%보다 꽤 낮게 잡는 까닭이 이거예요. 새 파드가 뜨는 동안 남은 파드들이 그 여유로 버텨요.

## 5. 늘릴 때는 바로 늘리고 줄일 때는 지켜본 다음 줄여요

요청이 줄어서 파드 다섯이 저마다 15%만 써요. 식에 넣으면 5 × 15 ÷ 60 = 1.25이고 올림하면 2예요. 그런데 HPA는 이 값을 곧바로 따르지 않아요. 아래 그림에서 빨간 구간을 보세요.

![가로는 시간, 세로는 파드 수. 회색 점선 아래 끝 2와 위 끝 10. 파드 수 선이 3에서 요청이 몰릴 때 5로 바로 오른다. 요청이 줄어든 뒤에도 빨갛게 칠한 5분 구간 동안 5에 머물다가 2로 내려온다.](img/26/k8s26-time.svg)
**그림 3.** 바빠지자 바로 5개로 늘었고 한가해진 뒤에는 정해 둔 시간(기본 5분) 동안 5개를 지키다가 2개로 줄었어요.
{ .fig-cap }

줄일 때 HPA는 지난 몇 분 동안 계산한 값을 모두 보고 그 가운데 가장 큰 값을 따라요. 기본 설정에서는 5분이에요.[^window] 요청이 잠깐 줄었다가 다시 몰릴 때 파드를 내렸다 띄우기를 되풀이하지 않으려는 거예요. 내린 파드를 다시 띄우려면 4절의 기다림이 또 들어서 줄이는 쪽을 더 아껴요.

그림의 회색 점선은 매니페스트의 두 끝이에요. `minReplicas: 2`라서 한가한 밤에도 2개 아래로는 줄이지 않아요. 파드 하나가 다시 뜨는 동안에도 다른 하나가 요청을 받아요. `maxReplicas: 10`이라서 아무리 바빠도 10개를 넘기지 않아요. 버그로 CPU를 끝없이 쓰는 파드가 노드를 다 차지하는 일을 막아 줘요.

## 6. 예약을 잘못 적으면 바쁜 정도도 잘못 재요

사용률은 사용량을 예약으로 나눈 값이었어요. 그러니 나누는 수가 바뀌면 같은 바쁨도 다르게 읽혀요. 누가 `web`의 CPU 예약을 넉넉하게 `1`(코어 하나)로 고쳤다고 해 볼게요. 아래 그림에서 사용량은 그대로 `450m`이에요. 두 막대의 퍼센트를 보세요.

![두 막대가 나란히 있다. 왼쪽 예약 500m 막대에 사용 450m, 위에 90%, 아래에 늘림. 오른쪽 빨간 예약 1 막대에 같은 사용 450m, 위에 빨간 45%, 아래에 빨간 그대로 3개. 가로 점선 목표 60%.](img/26/k8s26-requests.svg)
**그림 4.** 똑같이 `450m`을 써도 예약이 `1`이면 45%로 읽혀서 HPA는 파드를 늘리지 않아요.
{ .fig-cap }

3 × 45 ÷ 60 = 2.25를 올림하면 3이라 파드는 그대로 셋이에요. 파드는 똑같이 바쁜데 HPA 눈에는 여유가 있어 보여서 응답이 계속 느려요. 거꾸로 예약을 너무 작게 적으면 조금만 써도 사용률이 높게 나와서 파드가 쉽게 늘어나요.

예약을 아예 적지 않으면 나눌 수가 없어서 사용률을 구하지 못해요. 그러면 HPA는 그 지표로는 아무것도 하지 않아요.[^noreq] 10편에서 예약은 바쁠 때 쓰는 양에 맞춰 적었어요. HPA를 쓰면 그 값이 파드 수까지 정해요.

??? info "심화: CPU 말고 다른 숫자로도 늘릴 수 있나요?"
    CPU가 바쁜 정도를 잘 보여 주지 않는 프로그램을 맡길 때 보는 칸이에요.

    `metrics` 칸에는 메모리 사용률도 적을 수 있어요. 다만 일이 줄어도 메모리를 바로 내놓지 않는 프로그램이 많아요. 그런 프로그램은 파드를 늘려도 사용률이 내려가지 않아서 늘기만 할 수 있어요.

    초당 요청 수처럼 프로그램이 내놓는 숫자로 맞출 수도 있어요. 이런 숫자는 Metrics Server가 모으지 않아서 그 숫자를 쿠버네티스에 전해 주는 도구를 따로 깔아야 해요.[^custom] 지표를 여럿 적으면 HPA는 지표마다 파드 수를 계산하고 가장 큰 값을 골라요.[^algo]

## 정리

`web` 파드 셋은 예약 `500m` 가운데 `450m`을 써서 사용률이 90%였어요. HPA는 3 × 90 ÷ 60 = 4.5를 올림해서 파드를 5개로 정했어요. HPA는 Deployment의 `replicas`만 고치고 파드는 Deployment 컨트롤러가 만들어요. 그래서 HPA에 맡긴 Deployment의 매니페스트에는 `replicas`를 적지 않아요.

새 파드는 노드 자리를 얻고 준비를 마쳐야 일하니 목표 사용률에 여유를 둬요. 줄일 때는 몇 분 지켜본 다음 `minReplicas`까지만 줄여요. 이 계산은 모두 예약으로 나눈 값이라 예약을 바쁠 때 쓰는 양으로 적어야 HPA가 맞게 움직여요.

HPA가 늘리고 줄인 `web` 파드는 어느 것이 사라져도 상관없었어요. 데이터베이스 파드는 그렇지 않아요. 다음 편에서는 이 물음을 다뤄요. 파드가 다시 떠도 같은 이름과 같은 디스크를 받으려면 어떻게 해야 할까요?

### 새로 나온 말

- **사용률**(utilization): 예약한 CPU 가운데 실제로 쓰는 몫. 예약 `500m` 가운데 `450m`을 쓰면 90%예요.
- **HPA**(HorizontalPodAutoscaler): 사용률을 보고 Deployment의 `replicas`를 고치는 쿠버네티스 부품. 90%를 보고 `web`을 3개에서 5개로 늘렸어요.

[^algo]: 공식 문서의 식은 `desiredReplicas = ceil[currentReplicas * (currentMetricValue / desiredMetricValue)]`예요. 지표가 여럿이면 지표마다 계산해서 가장 큰 값을 골라요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#algorithm-details>
[^tol]: 지금 값과 목표의 비율이 1에 아주 가까우면 파드 수를 바꾸지 않아요. 얼마나 가까워야 하는지는 설정으로 정해요. 같은 문서 같은 절.
[^metrics]: HPA는 `metrics.k8s.io`라는 API에서 CPU와 메모리 사용량을 읽어요. 이 API는 보통 Metrics Server가 채워요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#support-for-resource-metrics>
[^loop]: HPA는 컨트롤 플레인 안의 컨트롤러로 돌고 정해진 간격마다 사용량을 다시 읽어요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#how-does-a-horizontalpodautoscaler-work>
[^dep]: Deployment 문서는 HPA가 파드 수를 맡고 있으면 `.spec.replicas`를 적지 말라고 해요. 적어 두면 apply할 때마다 그 값으로 돌아가요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#replicas>
[^ca]: 공식 문서는 노드 수를 맞추는 일을 노드 오토스케일링으로 따로 설명해요. <https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/>
[^window]: 줄이는 쪽의 안정화 구간(stabilization window)은 기본 300초이고 `behavior` 칸에서 바꿀 수 있어요. 늘리는 쪽은 기본으로 이 구간 없이 바로 따라요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#stabilization-window>
[^noreq]: 파드의 컨테이너 가운데 하나라도 그 자원의 requests가 없으면 사용률이 정해지지 않아서 HPA는 그 지표로는 아무것도 하지 않아요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#algorithm-details>
[^custom]: <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#scaling-on-custom-metrics>
