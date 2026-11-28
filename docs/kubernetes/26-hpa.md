# HPA: 바쁠 때 파드 늘리기

점심이 되면 빵집 앱에 주문이 몰려요. 주문 처리 파드 3개가 CPU를 거의 다 써서 주문 완료 화면이 늦게 떠요. 매니페스트의 `replicas`를 5로 고치면 풀리지만 점심마다 사람이 고치고 저녁마다 되돌릴 수는 없어요. 이 글을 읽고 나면 쿠버네티스가 파드가 얼마나 바쁜지 보고 파드 수를 스스로 맞추는 방법을 알게 돼요. 이 방법은 [10편](10-requests-limits.md)의 requests 위에 서 있어서 둘을 함께 알아야 제대로 써요.

!!! abstract "이 글에서 알게 되는 것"
    1. HPA는 파드가 예약한 CPU 가운데 얼마를 쓰는지를 사용률로 재요. 목표 사용률보다 높으면 파드를 늘리고 낮으면 줄여요.
    2. 새 파드 수는 "지금 파드 수 × 지금 사용률 ÷ 목표 사용률"을 올림한 값이에요. HPA는 Deployment의 `replicas`만 고치고 파드는 Deployment가 만들어요.
    3. 늘릴 때는 바로 늘리고 줄일 때는 몇 분 지켜본 다음 줄여요. requests를 잘못 적으면 HPA도 바쁜 정도를 잘못 재요.

## 1. 바쁜 정도는 예약한 CPU 가운데 쓰는 몫으로 재요

10편에서 주문 처리 파드는 CPU를 2개 예약했어요. 예약은 매니페스트의 `requests` 칸에 적은 값이에요. 점심이 되자 파드 셋이 저마다 CPU를 1.8개씩 써요.

"바쁘다"를 숫자 하나로 말하려면 무엇으로 나누면 될까요? 쿠버네티스는 예약으로 나눠요. 1.8을 2로 나누면 0.9, 곧 90%예요. 예약한 CPU 가운데 실제로 쓰는 몫을 **사용률**(utilization)이라고 해요.

빵집 주인은 파드가 예약의 60%쯤 쓸 때가 알맞다고 정했어요. 남은 40%는 주문이 갑자기 더 몰릴 때를 위한 여유예요. 아래 그림에서 막대와 빨간 점선을 함께 보세요.

![주문 처리 파드 셋의 막대. 막대마다 높이는 예약 2이고 그 안에 사용 1.8이 빨갛게 차 있다. 막대 위에 빨간 90%. 막대를 가로지르는 빨간 점선 목표 60%.](img/26/k8s26-busy.svg)
**그림 1.** 파드 셋이 모두 예약의 90%를 써서 목표 60%를 훌쩍 넘었어요.
{ .fig-cap }

사용률은 노드가 아무리 커도 파드마다 같은 잣대로 잴 수 있어요. 예약은 그 파드가 바쁠 때 쓸 거라고 적어 둔 양이니까요. 그래서 "예약 대비 몇 %"는 파드가 자기 몫에 얼마나 가까이 왔는지를 말해 줘요.

## 2. 목표 사용률에 맞춰 파드 수를 계산해요

이제 파드를 몇 개로 늘리면 될지 계산해요. 파드 셋이 함께 하는 일은 CPU 1.8개씩 세 번, 모두 5.4개만큼이에요. 파드 하나가 목표 60%로 일하면 CPU 1.2개만큼 해요. 5.4를 1.2로 나누면 4.5예요. 파드를 반 개만 띄울 수는 없으니 올림해서 5개예요.

같은 값을 사용률로 바로 구할 수도 있어요.

> 새 파드 수 = 지금 파드 수 × 지금 사용률 ÷ 목표 사용률

3 × 90 ÷ 60 = 4.5이고 올림하면 5예요. 공식 문서에 적힌 식도 이 꼴이에요.[^algo] 아래 그림에서 식의 칸을 하나씩 짚어 보세요.

![식이 칸으로 놓여 있다. 지금 파드 3, ×, 지금 사용률 90%, ÷, 목표 60%, =, 4.5, 오른쪽 화살표 끝에 빨간 올림 5.](img/26/k8s26-calc.svg)
**그림 2.** 파드 3개 × 90% ÷ 60%는 4.5이고 올림해서 5개가 돼요.
{ .fig-cap }

파드가 5개가 되면 일 5.4개만큼을 다섯이 나눠 해요. 하나에 1.08개씩이에요. 아래 그림에서 막대 높이를 그림 1과 비교해 보세요.

![주문 처리 파드 다섯의 막대. 막대마다 사용 1.08이 차 있고 위에 54%. 넷째와 다섯째 막대가 빨갛다. 회색 점선 목표 60%는 막대 위에 있다.](img/26/k8s26-after.svg)
**그림 3.** 파드가 다섯이 되자 저마다 54%를 써서 목표 60% 아래로 내려왔어요.
{ .fig-cap }

54%는 목표 60%와 조금 달라요. 그래도 HPA는 더 고치지 않아요. 목표와 아주 조금 다를 때는 그냥 두도록 정해져 있어서예요.[^tol] 작은 차이마다 파드를 넣었다 뺐다 하면 오히려 흔들리기만 하거든요.

이렇게 사용률을 보고 파드 수를 맞추는 쿠버네티스의 부품을 **HPA**(HorizontalPodAutoscaler)라고 해요. 파드 하나를 크게 하지 않고 파드를 옆으로 더 늘어놓는다는 뜻에서 "가로(horizontal)"가 붙었어요.

## 3. HPA는 replicas만 고치고 파드는 Deployment가 만들어요

HPA도 매니페스트로 적어요.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: order
spec:
  scaleTargetRef:          # 누구의 파드 수를 맞출지
    apiVersion: apps/v1
    kind: Deployment
    name: order
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 60   # 목표 사용률 60%
```

`scaleTargetRef`가 가리키는 것은 [7편](07-reconcile-loop.md)에서 만든 Deployment `order`예요. `minReplicas`와 `maxReplicas`는 파드 수의 아래 끝과 위 끝이에요. 이 둘은 5절에서 다시 봐요.

HPA는 파드를 직접 만들지 않아요. 아래 그림에서 빨간 화살표가 어디에 닿는지 보세요.

![원 모양으로 이어진 네 상자. ① 사용량 재기 (Metrics Server), ② 파드 수 계산 (HPA), ③ replicas 고치기 (Deployment), ④ 파드 만들기 (컨트롤러). ②에서 ③으로 가는 화살표와 ③ 상자가 빨갛다. 가운데 되풀이.](img/26/k8s26-loop.svg)
**그림 4.** HPA는 사용량을 받아 파드 수를 계산하고 Deployment의 `replicas`를 고쳐요. 파드는 Deployment 컨트롤러가 만들어요.
{ .fig-cap }

① 노드마다 파드의 CPU 사용량을 모아 두는 프로그램이 있어요. 흔히 Metrics Server를 써요.[^metrics] ② HPA는 거기서 사용량을 받아 2절의 식으로 파드 수를 계산해요. ③ 계산한 수를 Deployment의 `replicas`에 써요. ④ 그다음은 7편에서 본 대로예요. Deployment 컨트롤러가 원하는 5개와 지금 3개를 비교해서 2개를 더 만들어 달라고 해요.

HPA 자신도 조정 루프로 일해요. 원하는 상태는 "평균 사용률 60%"이고 지금 상태는 측정한 사용률이에요. HPA는 정해진 간격마다 이 둘을 비교해서 `replicas`를 맞춰요.[^loop]

여기서 7편 6절이 떠오를 거예요. 명령으로 바꾼 `replicas`는 다음 `kubectl apply`가 덮어썼어요. HPA가 바꾼 값도 똑같아요. 아래 그림에서 숫자가 어떻게 오가는지 보세요.

![저장소 원통 넷이 화살표로 이어진다. replicas 3 → HPA → replicas 5 → 빨간 kubectl apply order.yaml replicas: 3 → 빨간 replicas 3 → HPA → replicas 5.](img/26/k8s26-apply.svg)
**그림 5.** HPA가 5로 올린 `replicas`를 `order.yaml`의 `replicas: 3`이 3으로 되돌렸다가 HPA가 다시 5로 올려요.
{ .fig-cap }

apply 한 번에 바쁜 점심에 파드 둘이 내려갔다가 다시 떠요. 그래서 HPA에 맡긴 Deployment는 매니페스트에서 `replicas` 줄을 빼요.[^dep] 파드 수는 HPA 한 곳에서만 정하는 거예요.

## 4. 새 파드는 노드 자리를 얻고 준비를 마쳐야 일해요

`replicas`가 5가 되자 Deployment가 파드 둘을 더 만들어 달라고 했어요. 그런데 새 파드가 그 순간부터 주문을 받지는 않아요. 아래 그림에서 빨간 두 칸을 보세요.

![파드 다섯 칸. 주문 처리-1, -2, -3은 실행 중. 주문 처리-4는 빨간 점선 칸에 준비 중. 주문 처리-5는 빨간 점선 칸에 자리 없음 (Pending).](img/26/k8s26-new.svg)
**그림 6.** 새 파드 하나는 아직 준비 중이고 다른 하나는 놓일 노드가 없어 기다려요.
{ .fig-cap }

주문 처리-4는 노드에 자리를 얻었지만 프로그램이 뜨고 준비를 마치기까지 시간이 걸려요. [9편](09-service.md)에서 본 대로 준비가 끝나야 Service가 주문을 넘겨요. 준비됐는지는 [23편](23-probes.md)에서 본 readiness 프로브가 확인해요.

주문 처리-5는 아직 노드에 오르지도 못했어요. 10편 2절을 떠올려 보세요. 스케줄러는 예약의 합으로 노드를 골라요. 노드마다 예약한 CPU가 꽉 찼으면 모든 노드가 [22편](22-scheduler.md)에서 본 거르기에서 빠져요. 그래서 파드는 Pending으로 기다려요. HPA는 파드 수만 늘리고 노드는 늘리지 않아요. 노드까지 늘리려면 노드 수를 맞추는 다른 도구를 함께 써요.[^ca]

그래서 HPA는 주문이 몰리기 시작하고 조금 지나서야 효과를 내요. 목표 사용률을 100%보다 꽤 낮게 잡는 까닭도 이거예요. 새 파드가 뜨는 동안 남은 파드들이 그 여유로 버텨요.

## 5. 늘릴 때는 바로, 줄일 때는 천천히 해요

점심이 지나고 주문이 줄었어요. 파드 다섯이 저마다 CPU를 0.3개씩, 곧 15%만 써요. 2절의 식에 넣으면 5 × 15 ÷ 60 = 1.25이고 올림하면 2예요.

그런데 HPA는 이 값을 바로 따르지 않아요. 아래 그림에서 빨간 구간을 보세요.

![가로는 시간, 세로는 파드 수. 회색 점선 아래 끝 2와 위 끝 10. 파드 수 선이 3에서 점심에 5로 바로 오른다. 점심이 지나 사용률이 떨어진 뒤에도 빨갛게 칠한 구간 동안 5에 머물다가 2로 내려온다.](img/26/k8s26-time.svg)
**그림 7.** 점심에는 바로 5개로 늘었고 점심이 지난 뒤에는 한동안 5개를 지키다가 2개로 줄었어요.
{ .fig-cap }

줄일 때 HPA는 지난 몇 분 동안 계산한 값을 모두 보고 그 가운데 가장 큰 값을 따라요. 기본 설정에서는 5분이에요.[^window] 주문이 잠깐 줄었다 다시 몰릴 때 파드를 줄였다 늘리기를 되풀이하지 않으려는 거예요. 내린 파드를 다시 띄우려면 4절의 시간이 또 들어서 줄이는 쪽을 더 아껴요.

그림의 회색 점선이 HPA 매니페스트에 적은 끝이에요. `minReplicas: 2`라서 한가한 밤에도 2개 아래로는 줄이지 않아요. 파드 하나가 다시 뜨는 동안에도 다른 하나가 주문을 받아요. `maxReplicas: 10`이라서 아무리 바빠도 10개 넘게는 늘리지 않아요. 버그 때문에 CPU를 끝없이 쓰는 파드가 노드를 다 차지하는 일을 막아 줘요.

## 6. requests를 바르게 적어야 HPA가 바르게 재요

1절에서 사용률은 사용량을 예약으로 나눈 값이었어요. 그러니 나누는 수가 바뀌면 같은 바쁨도 다르게 읽혀요. 누가 주문 처리의 CPU 예약을 넉넉하게 4로 고쳤다고 해 볼게요.

아래 그림에서 사용량은 그대로 1.8이에요. 두 막대의 퍼센트를 비교해 보세요.

![두 막대가 나란히 있다. 왼쪽 예약 2 막대에 사용 1.8, 위에 90%, 아래에 늘림. 오른쪽 빨간 예약 4 막대에 같은 사용 1.8, 위에 빨간 45%, 아래에 빨간 그대로. 가로 점선 목표 60%.](img/26/k8s26-requests.svg)
**그림 8.** 똑같이 1.8을 써도 예약이 4이면 45%로 읽혀서 HPA는 파드를 늘리지 않아요.
{ .fig-cap }

파드는 똑같이 바쁜데 HPA 눈에는 여유가 있어 보여요. 그래서 점심에도 파드가 늘지 않고 주문이 밀려요. 거꾸로 예약을 너무 작게 적으면 조금만 써도 사용률이 높게 나와서 파드가 쉽게 늘어나요.

requests를 아예 적지 않으면 더 곤란해요. 나눌 수가 없으니 사용률을 구할 수 없고 HPA는 그 지표로는 아무것도 하지 않아요.[^noreq] 10편 6절에서 requests는 바쁠 때 쓰는 양으로 적자고 했어요. HPA를 쓸 때는 이 약속이 파드 수까지 정해요.

??? info "심화: CPU 말고 다른 것으로도 늘릴 수 있나요?"
    `metrics` 칸에는 메모리 사용률도 적을 수 있어요. 다만 메모리는 일이 줄어도 바로 줄지 않는 프로그램이 많아요. 그런 프로그램은 파드를 늘려도 사용률이 내려가지 않아서 늘어나기만 할 수 있어요.

    초당 주문 수처럼 프로그램이 직접 내놓는 숫자로 맞출 수도 있어요. 이런 숫자는 Metrics Server가 모으지 않아서 그 숫자를 쿠버네티스에 전해 주는 도구를 따로 깔아야 해요.[^custom] 지표를 여러 개 적으면 HPA는 지표마다 파드 수를 계산하고 그 가운데 가장 큰 값을 골라요.[^algo]

    파드 수 대신 파드 하나의 requests와 limits를 키우는 방법도 있어요. 이것을 세로 방향이라는 뜻에서 VPA(VerticalPodAutoscaler)라고 부르고 쿠버네티스에 기본으로 들어 있지 않은 별도 도구예요.

## 정리

점심의 주문 처리 파드 셋은 예약 2 가운데 1.8을 써서 사용률이 90%였어요. HPA는 3 × 90 ÷ 60 = 4.5를 올림해서 파드를 5개로 늘렸고 파드마다 54%로 내려왔어요. HPA는 Deployment의 `replicas`만 고치고 파드는 Deployment 컨트롤러가 만들어요. 그래서 HPA에 맡긴 Deployment의 매니페스트에는 `replicas`를 적지 않아요.

새 파드는 노드 자리를 얻고 준비를 마쳐야 일하니까 목표 사용률에 여유를 둬요. 줄일 때는 몇 분을 지켜본 다음 `minReplicas`까지만 줄여요. 이 모든 계산은 requests로 나눈 값이라서 requests를 바쁠 때 쓰는 양으로 적어야 HPA가 맞게 움직여요.

다음 [27편](27-statefulset.md)에서는 늘리고 줄여도 이름과 디스크를 지키는 파드를 볼게요.

### 새로 나온 말

- **사용률**: 예약한 CPU 가운데 실제로 쓰는 몫. 예약 2 가운데 1.8을 쓰면 90%예요.
- **HPA**: 사용률을 보고 Deployment의 `replicas`를 고치는 쿠버네티스 부품. HorizontalPodAutoscaler의 줄임말이에요.
- **Metrics Server**: 파드의 CPU와 메모리 사용량을 모아 HPA에 건네는 프로그램.
- **minReplicas와 maxReplicas**: HPA가 맞출 파드 수의 아래 끝과 위 끝. 주문 처리는 2와 10이에요.

[^algo]: 공식 문서의 식은 `desiredReplicas = ceil[currentReplicas * (currentMetricValue / desiredMetricValue)]`예요. ceil이 올림이에요. 지표가 여럿이면 지표마다 계산해서 가장 큰 값을 골라요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#algorithm-details>
[^tol]: 지금 값과 목표의 비율이 1에 아주 가까우면 HPA는 파드 수를 바꾸지 않아요. 얼마나 가까워야 하는지는 설정으로 정해요. 같은 문서 같은 절.
[^metrics]: HPA는 `metrics.k8s.io`라는 API에서 CPU와 메모리 사용량을 읽어요. 이 API는 보통 Metrics Server가 채워요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#support-for-resource-metrics>
[^loop]: HPA는 쿠버네티스 컨트롤 플레인 안의 컨트롤러로 돌고 정해진 간격마다 사용량을 다시 읽어요. 간격은 컨트롤러 설정으로 바꿀 수 있어요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#how-does-a-horizontalpodautoscaler-work>
[^dep]: Deployment 문서는 HPA가 파드 수를 맡고 있으면 `.spec.replicas`를 적지 말라고 해요. 적어 두면 apply할 때마다 그 값으로 돌아가요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#replicas>
[^ca]: 공식 문서는 노드 수를 맞추는 일을 노드 오토스케일링으로 따로 설명해요. <https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/>
[^window]: 줄이는 쪽의 안정화 구간(stabilization window)은 기본 300초이고 `behavior` 칸에서 바꿀 수 있어요. 늘리는 쪽은 기본으로 이 구간 없이 바로 따라요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#stabilization-window>
[^noreq]: 파드의 컨테이너 가운데 하나라도 그 자원의 requests가 없으면 사용률이 정해지지 않아서 HPA는 그 지표로는 아무것도 하지 않아요. <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#algorithm-details>
[^custom]: <https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#scaling-on-custom-metrics>
