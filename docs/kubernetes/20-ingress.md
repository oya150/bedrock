# Ingress와 Gateway: 바깥 요청이 클러스터로 들어오는 문

빵집 주문 앱이 클러스터 안에서는 잘 돌아요. 주문 화면 파드는 Service `order`로 주문을 넘기고 파드끼리 주소 하나로 닿아요([9편](09-service.md), [19편](19-pod-network.md)). 그런데 손님 휴대폰은 클러스터 바깥 인터넷에 있어요. 이 글을 읽고 나면 바깥 요청이 클러스터 안 Service까지 들어오는 문을 어떻게 세우는지 알게 돼요. 문을 어떻게 세우느냐에 따라 바깥 주소 개수와 규칙을 고칠 사람이 달라져서 처음에 잘 골라야 해요.

!!! abstract "이 글에서 알게 되는 것"
    1. Service 주소와 파드 주소는 클러스터 안에서만 통해요. 바깥에서 들어오려면 인터넷에서 닿는 주소와 문이 따로 있어야 해요.
    2. Ingress는 바깥 문 하나에 "이 호스트와 경로는 이 Service로"라는 규칙표를 둬요. 규칙을 실제로 지키는 것은 Ingress 컨트롤러예요.
    3. Gateway API는 문(Gateway)과 길(HTTPRoute)을 다른 문서로 나눠서 운영하는 사람과 앱 만드는 사람이 자기 칸만 고쳐요. 새로 시작하면 Gateway API를 권해요.

## 1. Service 주소는 클러스터 안에서만 닿아요

9편에서 Service `order`는 바뀌지 않는 주소 `10.96.0.20`을 받았어요. 주문 화면 파드는 이 주소로 주문을 보냈고 주문은 잘 닿았어요. 이번에는 손님 휴대폰이 같은 주소로 보내 본다고 해 볼게요.

아래 그림에서 클러스터 담장 바깥의 휴대폰과 빨간 ✗를 보세요.

![가운데 큰 상자 클러스터 안에 주문 화면 파드와 Service order 10.96.0.20, 주문 처리 파드 셋. 주문 화면 파드에서 Service order로 가는 회색 화살표. 왼쪽 담장 바깥 인터넷의 휴대폰에서 10.96.0.20으로 가는 빨간 화살표가 담장에서 빨간 ✗로 막힌다.](img/20/k8s20-open.svg)
**그림 1.** 클러스터 안의 주문 화면 파드는 `10.96.0.20`에 닿지만 바깥 휴대폰은 닿지 못해요.
{ .fig-cap }

휴대폰이 막히는 까닭은 이 주소들이 클러스터 안에서만 통하기 때문이에요. 9편 심화에서 본 것처럼 Service 주소는 노드마다 깔린 규칙으로만 존재하는 가상 주소예요. 19편의 파드 주소도 노드들끼리만 길을 알아요. 인터넷의 중간 컴퓨터들은 `10.96.0.20`으로 가는 길을 몰라요.[^svctype]

그래서 바깥에서 들어오려면 두 가지가 있어야 해요. 인터넷 어디서나 닿는 바깥 주소 하나와 그 주소로 온 요청을 클러스터 안 Service로 넘겨 주는 문이에요.

## 2. LoadBalancer Service는 Service마다 문을 하나씩 열어요

가장 단순한 방법은 Service 하나에 문 하나를 여는 거예요. Service를 만들 때 종류를 `LoadBalancer`로 적으면 클러스터 바깥의 로드밸런서가 바깥 주소 하나를 받아 그 Service 앞에 서요.[^svctype] 로드밸런서는 받은 요청을 뒤에 선 여러 서버에 나눠 보내는 장치예요([서버 네트워크 4편](../server-network/04-load-balancer.md)). 클라우드에서는 보통 클라우드가 로드밸런서를 만들어 붙여 줘요.

빵집 앱에서 손님이 닿아야 할 Service는 둘이에요. 화면을 내주는 `web`과 주문을 받는 `order`예요. 둘 다 `LoadBalancer`로 열면 아래 그림처럼 돼요. 바깥 주소가 몇 개인지 세어 보세요.

![왼쪽 휴대폰에서 화살표 둘. 하나는 로드밸런서 203.0.113.10을 지나 Service web으로, 다른 하나는 빨간 로드밸런서 203.0.113.11을 지나 Service order로 간다. 두 로드밸런서는 클러스터 담장 위에 걸쳐 있다.](img/20/k8s20-lb-each.svg)
**그림 2.** Service 둘을 `LoadBalancer`로 열었더니 바깥 주소도 `203.0.113.10`과 `203.0.113.11` 둘이 됐어요.
{ .fig-cap }

이렇게 해도 손님 요청은 들어와요. 그런데 Service가 늘수록 문도 늘어요. 빵집에 쿠폰과 리뷰 기능을 붙이면 문이 넷이 돼요. 클라우드는 보통 로드밸런서 하나마다 값을 받고 HTTPS 인증서도 문마다 챙겨야 해요.

더 큰 불편은 손님 쪽에 있어요. 손님 휴대폰은 `bakery.example`이라는 이름 하나로 화면도 받고 주문도 보내고 싶어요. 그런데 이 문은 요청이 어느 경로로 왔는지 보지 않고 받은 요청을 정해진 Service 하나로만 넘겨요. 이름 하나로 들어온 요청을 Service 여럿으로 나눠 보내려면 요청 안을 읽는 문이 있어야 해요.

## 3. Ingress는 문 하나에 "이 경로는 이 Service" 규칙표를 둬요

웹 요청에는 어느 이름으로 왔는지(호스트)와 어떤 경로를 원하는지가 적혀 있어요([네트워크 4편](../network/04-http.md)). 손님 휴대폰은 화면을 열 때 `bakery.example`의 `/`를 달라고 해요. 주문은 `bakery.example`의 `/order`로 보내요. 이 둘만 읽으면 문 하나로도 요청을 나눌 수 있어요.

쿠버네티스에서 이 규칙표를 적는 문서가 **Ingress**예요.[^ingress] 빵집의 Ingress는 이렇게 생겼어요.

```yaml
kind: Ingress
spec:
  rules:
  - host: bakery.example
    http:
      paths:
      - path: /order          # 주문은
        backend:
          service: {name: order, port: {number: 80}}
      - path: /               # 나머지 화면은
        backend:
          service: {name: web, port: {number: 80}}
```

실제 문서에는 경로를 어떻게 맞출지 적는 칸이 더 있어요. 여기서는 줄였어요. 아래 그림에서 문 하나로 들어온 요청 둘이 어디로 갈라지는지 보세요.

![왼쪽 휴대폰에서 바깥 주소 203.0.113.10 문 하나로 들어온다. 문 안쪽 규칙표 bakery.example: /order → order(빨강), / → web. 규칙표에서 빨간 화살표가 Service order로, 회색 화살표가 Service web으로 간다.](img/20/k8s20-ingress-rules.svg)
**그림 3.** 바깥 주소 `203.0.113.10` 하나로 들어온 요청이 경로에 따라 `order`와 `web`으로 갈라져요.
{ .fig-cap }

이제 바깥 주소는 하나예요. 쿠폰 Service를 새로 붙여도 규칙표에 `/coupon` 한 줄만 더하면 돼요.

## 4. 규칙을 실제로 지키는 것은 Ingress 컨트롤러예요

여기서 이런 생각이 들 거예요. Ingress 문서를 만들었으니 이제 문이 열렸을까요? 아직 아니에요. Ingress는 원하는 상태를 적은 문서일 뿐이고 그 문서를 읽고 따를 일꾼이 따로 있어야 해요. [7편](07-reconcile-loop.md)에서 본 컨트롤러와 같은 짜임이에요.

이 일꾼을 **Ingress 컨트롤러**라고 해요. Ingress 컨트롤러는 쿠버네티스에 처음부터 들어 있지 않아서 클러스터에 하나를 골라 깔아야 해요. 깔지 않으면 Ingress를 몇 장 만들어도 아무 일도 일어나지 않아요.[^ingress] 아래 그림에서 컨트롤러가 무엇을 읽고 무엇을 바꾸는지 보세요.

![왼쪽 Ingress 문서 bakery.example /order → order, / → web. 가운데 빨간 Ingress 컨트롤러가 ① 읽기 화살표로 문서를 읽고 ② 바꾸기 빨간 화살표로 오른쪽 프록시 설정 칸에 /order → order, / → web을 적는다. 아래 회색 점선 칸 컨트롤러 없음 → 아무 일 없음.](img/20/k8s20-controller.svg)
**그림 4.** Ingress 컨트롤러가 Ingress 문서를 읽어 자기 프록시 설정에 같은 규칙을 적어요.
{ .fig-cap }

Ingress 컨트롤러는 보통 클러스터 안에 파드로 떠 있는 프록시예요. 프록시는 요청을 받아 대신 다른 곳에 전해 주는 프로그램이에요. 컨트롤러 파드 자신은 2절의 `LoadBalancer` Service 하나로 바깥에 문을 열어요. 바깥 문이 컨트롤러 앞의 하나로 줄어든 거예요.

손님 주문 하나가 들어오는 길을 처음부터 따라가 볼게요. 아래 그림의 ①부터 차례로 보세요.

![왼쪽부터 휴대폰, 로드밸런서 203.0.113.10, 클러스터 담장 안 Ingress 컨트롤러 파드(빨강), Service order, 주문 처리 파드. 휴대폰 아래 bakery.example/order. ① 화살표가 휴대폰에서 로드밸런서로, ② 화살표가 컨트롤러로, ③ 빨간 화살표가 Service order로, ④ 빨간 화살표가 주문 처리 파드로 간다. 컨트롤러 아래 빨간 자물쇠 풀기, ③ 아래 빨간 /order.](img/20/k8s20-path.svg)
**그림 5.** 주문은 로드밸런서를 지나 Ingress 컨트롤러에 닿고 컨트롤러가 경로 `/order`를 보고 주문 처리 파드로 넘겨요.
{ .fig-cap }

그림에서 컨트롤러 아래에 "자물쇠 풀기"가 있어요. 손님은 `https://`로 보내서 요청이 잠겨 와요([서버 네트워크 1편](../server-network/01-tls.md)). 컨트롤러가 경로를 읽으려면 먼저 자물쇠를 풀어야 해요. 그래서 Ingress에는 인증서가 든 Secret([17편](17-secret.md))의 이름을 적는 `tls` 칸이 있어요. 컨트롤러가 그 인증서로 자물쇠를 풀고 안쪽 Service에는 풀린 요청을 넘겨요.[^ingress]

## 5. Ingress 한 장에 여러 사람의 칸이 섞여요

Ingress로 문 하나를 세웠어요. 그런데 빵집 앱이 커지면서 두 가지가 불편해져요.

첫째는 표준 칸이 적다는 거예요. Ingress의 표준 칸은 호스트, 경로, 인증서 정도예요. 주문 처리의 새 버전을 만들어 주문 열 개 가운데 하나만 새 버전에 보내 보고 싶다고 해 볼게요. Ingress에는 이걸 적는 표준 칸이 없어요. 그래서 컨트롤러마다 자기만 알아듣는 메모(annotation)를 붙여 이런 기능을 넣었어요. 메모를 적는 법이 컨트롤러마다 달라서 컨트롤러를 바꾸면 메모를 다시 써야 해요.

둘째는 한 문서에 여러 사람의 몫이 섞인다는 거예요. 아래 그림에서 Ingress 한 장의 칸마다 누가 고치는지 보세요.

![Ingress 문서 한 장을 세 칸으로 나눴다. 위 칸 tls 인증서, 호스트 bakery.example 옆에 운영. 가운데 칸 /order → order 옆에 주문 팀, / → web 옆에 화면 팀. 아래 빨간 칸 annotation 컨트롤러마다 다름. 세 사람이 한 장을 가리키는 화살표.](img/20/k8s20-ingress-mixed.svg)
**그림 6.** 인증서는 운영하는 사람, 경로는 앱 팀, 메모는 컨트롤러 종류에 따라 정해지는데 모두 한 장에 있어요.
{ .fig-cap }

주문 팀이 자기 경로 한 줄을 고치려 해도 인증서가 든 문서를 열어야 해요. 그 문서를 고칠 권한을 주면 인증서 칸까지 고칠 수 있어요. [18편](18-least-privilege.md)에서 본 최소 권한과 맞지 않아요.

## 6. Gateway API는 문과 길을 다른 문서로 나눠요

이 두 불편을 풀려고 쿠버네티스는 새 문서 묶음을 만들었어요. 이 묶음을 **Gateway API**라고 해요.[^gwapi] Gateway API는 Ingress 한 장에 섞여 있던 것을 세 문서로 나눠요.

- GatewayClass: 어떤 문지기 프로그램을 쓸지. 클러스터에 깐 컨트롤러 종류예요.
- Gateway: 문 하나. 바깥 주소, 받을 포트, 호스트, 인증서를 적어요. 운영하는 사람이 고쳐요.
- HTTPRoute: 길. "이 경로는 이 Service로"를 적고 어느 Gateway에 붙을지 적어요. 앱 팀이 고쳐요.

아래 그림에서 HTTPRoute 둘이 Gateway 하나에 붙는 모습을 보세요.

![맨 위 GatewayClass 문지기 종류. 그 아래 Gateway bakery 203.0.113.10 · 인증서 · 운영. 그 아래 HTTPRoute 둘, 왼쪽 web-route / → web 화면 팀, 오른쪽 빨간 order-route /order → order 주문 팀. 두 HTTPRoute에서 위 Gateway로 붙기 화살표가 간다.](img/20/k8s20-gateway-layers.svg)
**그림 7.** 문(Gateway)은 운영하는 사람이 하나 두고 길(HTTPRoute)은 팀마다 따로 적어 그 문에 붙여요.
{ .fig-cap }

이제 주문 팀은 `order-route`만 고치면 돼요. 권한도 그 문서에만 주면 되고 인증서가 든 Gateway는 건드리지 못해요.

첫째 불편이었던 "열 개 가운데 하나만 새 버전으로"도 HTTPRoute의 표준 칸으로 적어요. 받을 Service를 둘 적고 몫을 9와 1로 적으면 돼요.[^gwapi]

```yaml
kind: HTTPRoute
spec:
  parentRefs:
  - name: bakery          # 붙을 Gateway
  rules:
  - matches:
    - path: {value: /order}
    backendRefs:
    - {name: order, port: 80, weight: 9}
    - {name: order-v2, port: 80, weight: 1}
```

아래 그림에서 주문 열 개가 어디로 가는지 세어 보세요.

![왼쪽 주문 열 개 칸. order-route 상자를 지나 오른쪽 Service order로 아홉 개, 빨간 Service order-v2로 한 개가 간다. 화살표 옆에 9와 빨간 1.](img/20/k8s20-weight.svg)
**그림 8.** 몫을 9와 1로 적으면 주문 열 개 가운데 아홉은 `order`로, 하나는 `order-v2`로 가요.
{ .fig-cap }

메모가 표준 칸으로 들어왔으니 Gateway API를 지키는 컨트롤러라면 어느 것으로 바꿔도 같은 문서가 통해요. 다만 Gateway API도 쿠버네티스에 처음부터 들어 있지 않아요. 문서 종류를 따로 깔고 그것을 지킬 컨트롤러도 골라 깔아야 해요.[^gwapi]

그럼 무엇을 쓸까요? 쿠버네티스 공식 문서는 Ingress에 새 기능을 더하지 않겠다고 밝히고 Gateway API를 권해요.[^ingress] 그래서 새로 문을 세운다면 Gateway API로 시작하는 편이 좋아요. 이미 Ingress로 잘 돌고 있다면 급하게 옮기지 않아도 돼요. Ingress가 없어지는 것은 아니거든요. 주문 장부 데이터베이스처럼 웹 요청이 아닌 연결을 바깥에 열어야 하면 2절의 `LoadBalancer` Service를 써요.

## 정리

Service 주소와 파드 주소는 클러스터 안에서만 통해서 손님 휴대폰은 `10.96.0.20`에 닿지 못해요. `LoadBalancer` Service로 바깥 문을 열 수 있지만 Service마다 문과 바깥 주소가 하나씩 늘고 경로를 보고 나눠 주지도 못해요.

Ingress는 바깥 문 하나에 "`/order`는 `order`로, `/`는 `web`으로" 같은 규칙표를 둬요. 그 규칙을 지키는 것은 클러스터에 깐 Ingress 컨트롤러이고 컨트롤러는 HTTPS 자물쇠도 풀어 줘요. Gateway API는 Ingress에 섞여 있던 칸을 문(Gateway)과 길(HTTPRoute)로 나눠요. 그래서 운영하는 사람과 앱 팀이 자기 문서만 고치고 새 버전에 열 개 중 하나만 보내기 같은 일도 표준 칸으로 적어요.

다음 [21편](21-network-policy.md)에서는 클러스터 안에서 어느 파드가 어느 파드에 닿아도 되는지 정하는 방법을 볼게요.

### 새로 나온 말

- **LoadBalancer Service**: 클러스터 바깥 로드밸런서와 바깥 주소를 하나 받는 Service 종류. `order`를 이렇게 열면 `203.0.113.11` 같은 주소가 생겨요.
- **Ingress**: 바깥 문 하나에 호스트와 경로별로 어느 Service로 보낼지 적는 규칙표. `/order → order`, `/ → web`이었어요.
- **Ingress 컨트롤러**: Ingress 문서를 읽고 그대로 요청을 나눠 주는 프록시 프로그램. 클러스터에 골라 깔아야 해요.
- **Gateway API**: 문(Gateway)과 길(HTTPRoute)을 다른 문서로 나눈 새 문서 묶음. 문지기 종류는 GatewayClass로 골라요.
- **HTTPRoute**: 경로를 어느 Service로 보낼지 적고 Gateway에 붙는 문서. 몫(weight)으로 열 개 중 하나만 새 버전에 보낼 수 있어요.

[^svctype]: Service 종류 문서. 기본 종류(ClusterIP)는 클러스터 안에서만 닿고 `LoadBalancer`는 바깥 로드밸런서로 Service를 열어요. 로드밸런서를 실제로 만드는 쪽은 클러스터가 도는 곳(클라우드 등)이에요. <https://kubernetes.io/docs/concepts/services-networking/service/#publishing-services-service-types>
[^ingress]: Ingress 문서. Ingress는 바깥에서 클러스터 안 Service로 가는 HTTP와 HTTPS 길을 규칙으로 적어요. Ingress 컨트롤러가 있어야 동작하고 Ingress만 만들어서는 아무 효과가 없다고 적어요. 인증서는 `tls` 칸에 Secret 이름으로 적어요. 같은 문서에 Ingress API는 더 바뀌지 않고 Gateway API를 권한다는 안내가 있어요. <https://kubernetes.io/docs/concepts/services-networking/ingress/>
[^gwapi]: Gateway API 문서. GatewayClass, Gateway, HTTPRoute로 나눠 역할마다 고치는 문서를 다르게 하고 HTTPRoute의 `backendRefs`에 몫(`weight`)을 적어 요청을 나눠요. 문서 종류는 따로 깔아야 해요. <https://kubernetes.io/docs/concepts/services-networking/gateway/>, <https://gateway-api.sigs.k8s.io/>
