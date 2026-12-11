# Ingress와 Gateway API: 바깥 요청이 클러스터로 들어오는 문

클러스터 안에 Service가 둘 있어요. 화면을 내주는 `web`과 데이터를 돌려주는 `api`예요. Service는 파드들 앞에 세우는 바뀌지 않는 이름과 주소예요([9편](09-service.md)). 브라우저는 `https://example.com`으로 화면을 열고 `https://example.com/api/items`로 데이터를 가져와야 해요. 그런데 브라우저는 클러스터 바깥 인터넷에 있어요.

이 편의 질문은 하나예요. **바깥에서 온 요청을 클러스터 안 여러 Service에 어떻게 나눠 보낼까요?** 답을 미리 말하면 바깥 주소 하나로 받는 문을 세우고 그 문에 "이 호스트와 경로는 이 Service로"라는 규칙표를 둬요. 표를 지키는 프로그램은 따로 깔아야 하고 요즘은 문과 길을 나눠 적는 방식을 권해요.

!!! abstract "이 글에서 알게 되는 것"
    1. Service 주소와 파드 주소는 클러스터 안에서만 닿아요. Service마다 바깥 주소를 하나씩 받을 수 있지만 그 문은 경로를 읽지 않아요.
    2. 바깥 문 하나에 호스트·경로 규칙표(Ingress)를 두면 요청을 Service 여럿에 나눠요. 표를 읽고 실제로 나누는 것은 따로 깐 프로그램(Ingress 컨트롤러)이에요.
    3. Gateway API는 문(Gateway)과 길(HTTPRoute)을 다른 문서로 나눠서 클러스터 운영자와 앱 개발자가 자기 문서만 고쳐요.

## 1. Service 주소는 클러스터 안에서만 닿아요

두 Service를 보면 이래요.

```text
$ kubectl get services
NAME   TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)   AGE
web    ClusterIP   10.96.0.10   <none>        80/TCP    3d
api    ClusterIP   10.96.0.11   <none>        80/TCP    3d
```

`EXTERNAL-IP`가 `<none>`이에요. 바깥 주소가 없다는 뜻이에요. `10.96.0.10`은 노드마다 깔린 규칙으로만 있는 주소이고 그 뒤의 파드 주소도 노드들끼리만 길을 알아요([19편](19-pod-network.md)). 인터넷의 장비들은 이 주소로 가는 길을 몰라요.[^svctype] 아래 그림에서 화살표는 요청이 가는 길이에요.

![가운데 클러스터 상자 안에 web 파드에서 Service api 10.96.0.11로 회색 화살표. 왼쪽 클러스터 바깥 브라우저에서 10.96.0.11로 가는 빨간 화살표가 클러스터 경계에서 빨간 가위표로 막힌다.](img/20/k8s20-open.svg)
**그림 1.** 클러스터 안 파드는 `10.96.0.11`에 닿지만 바깥 브라우저는 닿지 못해요.
{ .fig-cap }

가장 단순한 방법은 Service 종류를 `type: LoadBalancer`로 바꾸는 거예요. 그러면 클러스터가 도는 곳(보통 클라우드)이 로드밸런서를 하나 만들어 바깥 주소를 붙여 줘요.[^svctype] 로드밸런서는 주소 하나로 요청을 받아 서버 여러 대에 나눠 넘기는 것이에요([서버 네트워크 4편](../server-network/04-load-balancer.md)).

```text
$ kubectl get services
NAME   TYPE           CLUSTER-IP   EXTERNAL-IP    PORT(S)        AGE
web    LoadBalancer   10.96.0.10   203.0.113.10   80:31380/TCP   1m
api    LoadBalancer   10.96.0.11   203.0.113.11   80:30722/TCP   1m
```

이제 바깥에서 들어와요. 그런데 Service마다 로드밸런서와 바깥 주소가 하나씩 늘어요. 게다가 이 문은 주소와 포트만 보고 자기 Service로 넘겨요. 서버 네트워크 4편에서 본 L4 로드밸런서 자리예요. 이름 `example.com` 하나로 받아서 경로가 `/api`면 `api`로, 나머지는 `web`으로 보내려면 요청 안을 읽는 문이 있어야 해요.

## 2. Ingress는 문 하나에 호스트·경로 규칙표를 둬요

HTTP 요청에는 어느 이름으로 찾아왔는지(호스트)와 무엇을 원하는지(경로)가 적혀 있어요([네트워크 4편](../network/04-http.md)). `https://example.com/api/items`라면 호스트는 `example.com`, 경로는 `/api/items`예요. 문이 이 둘을 읽으면 바깥 주소 하나로 받은 요청을 Service 여럿에 나눌 수 있어요. 서버 네트워크 4편의 L7 로드밸런서가 하는 일이에요.

쿠버네티스에서 이 규칙표를 적는 매니페스트(원하는 상태를 적은 문서)가 **Ingress**예요.[^ingress]

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: site
spec:
  rules:
  - host: example.com
    http:
      paths:
      - path: /api              # /api로 시작하면
        pathType: Prefix
        backend:
          service: {name: api, port: {number: 80}}
      - path: /                 # 나머지는
        pathType: Prefix
        backend:
          service: {name: web, port: {number: 80}}
  - host: docs.example.com      # 호스트가 다르면 다른 Service로
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service: {name: docs, port: {number: 80}}
```

`pathType: Prefix`는 경로가 그 값으로 시작하면 맞는다는 뜻이에요. `/api/items`는 `/`와 `/api`에 둘 다 맞는데 이럴 때는 더 길게 맞는 `/api`가 이겨요.[^ingress] 아래 그림에서 문 하나로 들어온 요청 셋이 어디로 갈라지는지 보세요.

![왼쪽 요청 셋 example.com/api/items(빨강), example.com/, docs.example.com/. 가운데 바깥 주소 203.0.113.10 상자 안 규칙표 세 줄 example.com /api → api(빨강), example.com / → web, docs.example.com / → docs. 규칙표에서 빨간 화살표가 api로, 회색 화살표가 web과 docs로 간다.](img/20/k8s20-rules.svg)
**그림 2.** 바깥 주소 `203.0.113.10` 하나로 들어온 요청이 호스트와 경로에 따라 `api`, `web`, `docs`로 갈라져요.
{ .fig-cap }

바깥 주소는 하나로 줄었어요. Service를 새로 붙여도 표에 줄 하나만 더하면 돼요.

## 3. 규칙표를 지키는 것은 Ingress 컨트롤러예요

Ingress를 만들었으니 이제 문이 열렸을까요? 아직이에요. Ingress는 원하는 상태를 적은 문서일 뿐이에요. 그 문서를 읽고 따를 컨트롤러(원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램, [7편](07-reconcile-loop.md))가 있어야 해요.

이 프로그램을 **Ingress 컨트롤러**라고 해요. 쿠버네티스에 처음부터 들어 있지 않아서 클러스터에 하나를 골라 깔아야 해요. 깔지 않으면 Ingress를 몇 장 만들어도 아무 일도 일어나지 않아요.[^ingress] `kubectl get ingress`의 `ADDRESS`를 보면 알 수 있어요.

```text
$ kubectl get ingress            # 컨트롤러를 깔기 전
NAME   CLASS   HOSTS                          ADDRESS        PORTS   AGE
site   nginx   example.com,docs.example.com                  80      5m

$ kubectl get ingress            # 컨트롤러를 깐 다음
NAME   CLASS   HOSTS                          ADDRESS        PORTS   AGE
site   nginx   example.com,docs.example.com   203.0.113.10   80      5m
```

컨트롤러가 없으면 `ADDRESS`가 비어 있어요. 문서는 받았는데 문을 세운 프로그램이 없다는 뜻이에요. `CLASS`의 `nginx`는 이 표를 어느 컨트롤러가 맡을지 Ingress의 `ingressClassName`에 적은 값이에요.

Ingress 컨트롤러는 보통 클러스터 안에 파드로 떠 있는 프록시예요. 프록시는 요청을 받아 대신 다른 곳에 전해 주는 프로그램이에요. 컨트롤러는 Ingress를 지켜보다가 바뀌면 자기 프록시 설정을 같은 규칙으로 고쳐요. 컨트롤러 자신은 1절의 `type: LoadBalancer` Service 하나로 바깥 주소를 받아요. 그래서 바깥 문은 컨트롤러 앞의 하나뿐이에요. 아래 그림에서 요청 하나가 들어오는 길을 ①부터 따라가 보세요.

![왼쪽부터 브라우저와 그 위 example.com/api/items, 로드밸런서 203.0.113.10, 클러스터 상자 안 빨간 Ingress 컨트롤러 파드, api 파드. 화살표 ①이 브라우저에서 로드밸런서로, ②가 컨트롤러로, ③ 빨간 화살표가 api 파드로 간다. 컨트롤러 아래 빨간 글씨 /api 읽기, TLS 풀기.](img/20/k8s20-path.svg)
**그림 3.** 요청은 로드밸런서를 지나 Ingress 컨트롤러에 닿고 컨트롤러가 경로 `/api`를 읽어 `api`의 파드로 넘겨요.
{ .fig-cap }

컨트롤러 아래의 "TLS 풀기"를 보세요. 브라우저는 `https://`로 보내서 요청이 TLS로 잠겨 와요. TLS는 주고받는 데이터를 암호화하고 상대가 진짜인지 확인하는 약속이에요([서버 네트워크 1편](../server-network/01-tls.md)). 경로를 읽으려면 먼저 풀어야 해서 컨트롤러가 인증서를 들고 있어야 해요. 인증서는 민감한 값을 담아 두는 Secret([17편](17-secret.md))에 넣고 Ingress에는 그 이름만 적어요.[^ingress]

```yaml
spec:
  ingressClassName: nginx
  tls:
  - hosts: [example.com, docs.example.com]
    secretName: example-tls     # 인증서가 든 Secret
```

## 4. Gateway API는 문과 길을 다른 문서로 나눠요

Ingress로 문 하나를 세웠어요. 그런데 쓰다 보면 두 가지가 불편해요.

첫째는 표준 항목이 적다는 거예요. Ingress에는 호스트, 경로, 인증서 정도만 있어요. `api`의 새 판 `api-v2`를 띄우고 요청 열 개 가운데 하나만 보내 보고 싶어도 적을 항목이 없어요. 그래서 컨트롤러마다 자기만 알아듣는 메모(annotation)로 이런 기능을 넣었어요. 메모를 적는 법이 컨트롤러마다 달라서 컨트롤러를 바꾸면 메모를 다시 써야 해요.

둘째는 한 문서에 여러 사람의 몫이 섞인다는 거예요. 인증서와 호스트는 클러스터 운영자가 챙기고 경로 줄은 앱 개발자가 고쳐요. `api` 개발자가 자기 경로 한 줄을 고치려면 인증서까지 든 문서를 고칠 권한을 받아야 해요. 꼭 필요한 만큼만 권한을 주는 최소 권한([18편](18-least-privilege.md))과 맞지 않아요.

이 둘을 풀려고 쿠버네티스는 새 문서 묶음을 만들었어요. 이 묶음을 **Gateway API**라고 해요.[^gwapi] Ingress 한 장에 섞여 있던 것을 셋으로 나눠요.

- GatewayClass: 어떤 컨트롤러가 문을 맡을지. 클러스터에 깐 컨트롤러 종류예요.
- Gateway: 문 하나. 받을 포트와 호스트, 인증서를 적어요. 운영자가 고쳐요.
- HTTPRoute: 길. "이 경로는 이 Service로"를 적고 어느 Gateway에 붙을지 적어요. 앱 개발자가 고쳐요.

아래 그림에서 HTTPRoute 둘이 Gateway 하나에 붙는 모습을 보세요.

![맨 위 GatewayClass 컨트롤러 종류. 선으로 이어진 그 아래 Gateway site 443 · example.com · 인증서, 옆에 운영자. 그 아래 HTTPRoute 둘. 왼쪽 HTTPRoute web / → web 아래 web 개발자, 오른쪽 빨간 HTTPRoute api /api → api 90, api-v2 10 아래 빨간 api 개발자. 두 HTTPRoute에서 Gateway로 선이 이어지고 오른쪽 선이 빨갛다.](img/20/k8s20-gateway.svg)
**그림 4.** 문(Gateway)은 운영자가 하나 두고 길(HTTPRoute)은 개발자마다 따로 적어 그 문에 붙여요.
{ .fig-cap }

`api` 개발자가 적는 HTTPRoute는 이래요. 새 판에 열 개 중 하나를 보내는 일도 표준 항목 `weight`로 적어요.[^gwapi]

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: api
spec:
  parentRefs:
  - name: site                  # 붙을 Gateway
  hostnames: [example.com]
  rules:
  - matches:
    - path: {type: PathPrefix, value: /api}
    backendRefs:
    - {name: api, port: 80, weight: 90}
    - {name: api-v2, port: 80, weight: 10}
```

권한도 이 문서에만 주면 돼요. 인증서가 든 Gateway는 건드리지 못해요. 메모가 표준 항목으로 들어왔으니 Gateway API를 지키는 컨트롤러라면 어느 것으로 바꿔도 같은 문서가 통해요. 다만 Gateway API의 문서 종류도 쿠버네티스에 처음부터 들어 있지 않아서 따로 깔고 그것을 지킬 컨트롤러도 골라 깔아야 해요.

그럼 무엇을 쓸까요? 쿠버네티스 공식 문서는 Ingress를 더 고치지 않고 Gateway API를 권한다고 적어요.[^ingress] 새로 문을 세운다면 Gateway API로 시작하는 편이 나아요. 이미 Ingress로 잘 돌고 있다면 서두를 까닭은 없어요. Ingress가 없어지지는 않거든요. 데이터베이스처럼 HTTP가 아닌 연결을 바깥에 열어야 하면 1절의 `type: LoadBalancer`를 써요. 경로를 읽을 일이 없으니까요.

## 정리

Service 주소와 파드 주소는 클러스터 안에서만 닿아서 바깥 브라우저는 `10.96.0.11`에 닿지 못해요. `type: LoadBalancer`로 바깥 주소를 받을 수 있지만 Service마다 하나씩 늘고 경로를 보고 나누지도 못해요.

Ingress는 바깥 문 하나에 "`example.com`의 `/api`는 `api`로, `/`는 `web`으로" 같은 규칙표를 둬요. 그 표를 지키는 것은 클러스터에 깐 Ingress 컨트롤러이고 컨트롤러가 TLS도 풀어요. Gateway API는 Ingress에 섞여 있던 것을 문(Gateway)과 길(HTTPRoute)로 나눠요. 그래서 운영자와 개발자가 자기 문서만 고치고 새 판에 요청 일부만 보내는 일도 표준 항목으로 적어요.

이제 바깥 요청이 들어오는 문이 생겼어요. 그런데 클러스터 안에서는 아직 어느 파드든 다른 파드에 닿아요. 다음 [21편](21-network-policy.md)의 질문은 이거예요. 파드끼리 필요한 길만 열어 두려면 어떻게 해야 할까요?

### 새로 나온 말

- **Ingress**: 바깥 문 하나에 호스트와 경로별로 어느 Service로 보낼지 적는 규칙표. `example.com/api`는 `api`로, 나머지는 `web`으로 보냈어요.
- **Ingress 컨트롤러**: Ingress를 읽고 그대로 요청을 나눠 주는 프록시 프로그램. 클러스터에 골라 깔아야 하고 없으면 `ADDRESS`가 비어 있어요.
- **Gateway API**: 문(Gateway)과 길(HTTPRoute)을 다른 문서로 나눈 새 문서 묶음. `api` 개발자는 HTTPRoute 하나로 `api-v2`에 요청 열 개 중 하나를 보냈어요.

[^svctype]: Service 종류 문서. 기본 종류(ClusterIP)는 클러스터 안에서만 닿고 `LoadBalancer`는 바깥 로드밸런서로 Service를 열어요. 로드밸런서를 실제로 만드는 쪽은 클러스터가 도는 곳(클라우드 등)이에요. <https://kubernetes.io/docs/concepts/services-networking/service/#publishing-services-service-types>
[^ingress]: Ingress 문서. Ingress는 바깥에서 클러스터 안 Service로 가는 HTTP와 HTTPS 길을 규칙으로 적고 Ingress 컨트롤러가 있어야 동작해요. 여러 경로가 맞으면 가장 길게 맞는 경로가 먼저예요. 인증서는 `tls`에 Secret 이름으로 적어요. 같은 문서에 Ingress는 더 고치지 않고(frozen) 새 기능은 Gateway API에 더한다는 안내가 있어요. <https://kubernetes.io/docs/concepts/services-networking/ingress/>
[^gwapi]: Gateway API 문서. GatewayClass, Gateway, HTTPRoute로 나눠 역할마다 고치는 문서를 다르게 하고 HTTPRoute의 `backendRefs`에 `weight`를 적어 요청을 나눠요. 문서 종류는 따로 깔아야 해요. <https://kubernetes.io/docs/concepts/services-networking/gateway/>, <https://gateway-api.sigs.k8s.io/>
