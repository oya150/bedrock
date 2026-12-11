# Service: 자꾸 바뀌는 파드를 이름 하나로 찾아가기

화면을 만드는 파드 `front`가 상품 목록을 돌려주는 파드 `catalog`에 요청을 보내요. 어제까지 잘 되던 요청이 오늘 아침부터 답 없이 끊겨요. `catalog` 파드는 멀쩡히 세 개 떠 있는데도요.

이 편의 질문은 하나예요. **파드 IP가 계속 바뀌는데 어떻게 찾아갈까요?** 답을 미리 말하면 파드들 앞에 바뀌지 않는 이름과 주소를 하나 세워요(Service). 그 뒤에 선 파드 목록은 이름표로 따로 챙기고 이름은 DNS가 주소로 바꿔 줘요.

!!! abstract "이 글에서 알게 되는 것"
    1. 쿠버네티스는 파드를 고쳐 쓰지 않고 새로 만들어요. 새 파드는 주소(IP)도 새로 받아서 파드 주소를 적어 두면 언젠가 막혀요.
    2. Service는 파드들 앞에 바뀌지 않는 이름과 주소를 세워요. 뒤에 선 파드는 이름표(라벨)로 고르고 준비된 파드의 주소만 목록에 올려요.
    3. 이름을 숫자 주소로 바꿔 주는 전화번호부(DNS)에 Service 이름이 올라 있어서 부르는 쪽은 `catalog`라는 이름 하나만 알면 돼요.

## 1. 새로 뜬 파드는 주소도 새로 받아요

쿠버네티스에서는 파드마다 IP 주소가 하나씩 붙어요.[^podip] IP 주소는 네트워크에서 컴퓨터마다 붙는 숫자 주소예요([컴퓨터 11편](../computer/11-how-messages-travel.md)). 노드 A·B·C(파드가 실제로 도는 컴퓨터)에 `catalog` 파드가 하나씩 떠 있고 주소는 이래요.

```text
$ kubectl get pods -o wide
NAME                 READY   STATUS    IP         NODE
catalog-4e1a-k2p4q   1/1     Running   10.1.0.5   node-a
catalog-4e1a-m8x1z   1/1     Running   10.1.1.6   node-b
catalog-4e1a-t5r7v   1/1     Running   10.1.2.7   node-c
```

`front`는 `10.1.0.5`의 8080번 포트로 요청을 보내도록 적어 두었어요. 포트는 한 컴퓨터 안에서 어느 프로그램이 받을지 정하는 번호예요([네트워크 1편](../network/01-ports.md)).

밤사이 `catalog`의 이미지를 새 판으로 바꿨어요. 파드를 찍어 내는 틀이 바뀌면 쿠버네티스는 새 틀로 파드를 새로 만들어 하나씩 바꿔 끼워요([8편](08-rolling-update.md)). 아침의 목록은 이래요.

```text
catalog-9b3f-a3k9d   1/1     Running   10.1.0.8   node-a
catalog-9b3f-h6q2s   1/1     Running   10.1.1.9   node-b
catalog-9b3f-z7c4p   1/1     Running   10.1.2.4   node-c
```

`front`는 여전히 `10.1.0.5`로 보내요. 아래 그림에서 어제와 오늘을 비교해 보세요. 화살표는 이 편에서 요청이 가는 길이에요.

![두 장면. 왼쪽 어제: front 파드 안에 적은 주소 10.1.0.5. 화살표가 catalog 파드 10.1.0.5로 가고 옆 파드 10.1.1.6, 10.1.2.7. 오른쪽 오늘: front 파드 안 빨간 10.1.0.5. 빨간 화살표가 빨간 점선 빈 칸 10.1.0.5에 닿고 빨간 가위표. 옆에 새 파드 10.1.0.8, 10.1.1.9, 10.1.2.4.](img/09/k8s09-open.svg)
**그림 1.** 파드는 다시 세 개가 떴지만 `front`가 적어 둔 `10.1.0.5`에는 이제 아무도 없어요.
{ .fig-cap }

```text
curl: (28) Failed to connect to 10.1.0.5 port 8080 after 3001 ms: Timeout was reached
```

쿠버네티스는 파드를 고쳐 쓰지 않고 지운 다음 새로 만들어요. 틀이 바뀔 때도, 누가 파드를 지울 때도, 노드가 고장 날 때도 그래요. 새로 만든 파드는 IP도 새로 받고 옛 IP를 물려받는다는 보장은 없어요. 그래서 파드 IP를 적어 두면 언젠가는 이렇게 막혀요. 바뀌지 않는 주소가 따로 있어야 해요.

## 2. Service는 바뀌지 않는 주소를 파드들 앞에 세워요

가게에 전화를 걸 때 직원 휴대폰 번호를 알 필요는 없어요. 대표 번호로 걸면 그날 일하는 누군가가 받아요. 직원이 바뀌어도 대표 번호는 그대로예요. 쿠버네티스에도 이런 대표 번호가 있어요. 파드들 앞에 세우는 바뀌지 않는 이름과 주소를 **Service**라고 해요. 매니페스트(원하는 상태를 적은 문서)는 이렇게 생겼어요.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: catalog
spec:
  selector:
    app: catalog       # 이 이름표가 붙은 파드에게 넘기기
  ports:
  - port: 80           # Service로 받는 포트
    targetPort: 8080   # 파드에서 프로그램이 듣는 포트
```

이 문서를 보내면 쿠버네티스가 Service에 주소를 하나 줘요.

```text
$ kubectl get service catalog
NAME      TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)   AGE
catalog   ClusterIP   10.96.0.20   <none>        80/TCP    5m
```

`10.96.0.20`이 Service 주소예요.[^svc] 이 주소는 Service를 지우지 않는 한 바뀌지 않아요. `front`는 파드 주소 대신 이 주소로 보내고 Service는 받은 요청을 뒤에 선 파드 가운데 하나에 넘겨요. 서버 여러 대 앞에서 요청을 받아 하나에 넘겨 주는 로드밸런서([서버 네트워크 4편](../server-network/04-load-balancer.md))와 같은 자리예요.

![front 파드 안에 적은 주소 빨간 10.96.0.20. front에서 빨간 화살표가 가운데 빨간 테두리 Service catalog 10.96.0.20 상자로 가고 Service에서 빨간 화살표가 오른쪽 가운데 파드 10.1.1.9로 간다. 위아래 파드 10.1.0.8, 10.1.2.4.](img/09/k8s09-svc.svg)
**그림 2.** `front`는 `10.96.0.20`으로 보내고 Service가 그 요청을 파드 셋 가운데 `10.1.1.9`에 넘겼어요.
{ .fig-cap }

내일 파드가 또 바뀌어도 `front`는 아무것도 고치지 않아요. 그런데 Service는 지금 뒤에 선 파드가 누구인지 어떻게 알까요? 파드 IP를 하나하나 적어 두면 그림 1과 똑같이 금방 낡을 거예요.

## 3. Service는 라벨로 뒤에 선 파드를 골라요

Service는 IP 대신 파드에 붙은 이름표를 봐요. 파드에는 `app=catalog`처럼 이름과 값으로 된 이름표를 붙일 수 있어요. 이 이름표를 라벨이라고 해요. 라벨은 파드를 찍어 내는 틀에 적혀 있어서 바꿔 끼운 새 파드도 같은 라벨을 달고 떠요.

2절 매니페스트의 `selector: app: catalog`는 "`app=catalog` 라벨이 붙은 파드 모두"라는 조건이에요. 라벨로 파드를 고르는 이 조건을 **라벨 셀렉터**(label selector)라고 해요.[^label] 쿠버네티스의 컨트롤러가 이 조건에 맞는 파드를 찾아 그 주소를 목록 하나에 모아요. 컨트롤러는 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램이에요([7편](07-reconcile-loop.md)). 이 목록의 이름은 EndpointSlice예요.

```text
$ kubectl get endpointslices -l kubernetes.io/service-name=catalog
NAME            ADDRESSTYPE   PORTS   ENDPOINTS                      AGE
catalog-x7k2p   IPv4          8080    10.1.0.8,10.1.1.9,10.1.2.4     5m
```

목록에 오르려면 라벨만 맞아서는 안 돼요. 파드가 요청을 받을 준비도 마쳐야 해요. 아래 그림에서 목록에 오른 파드와 빠진 파드를 가려 보세요.

![가운데 Service catalog 10.96.0.20 아래 빨간 셀렉터 app=catalog. 오른쪽 catalog 파드 10.1.0.8, 10.1.1.9, 10.1.2.4 옆에 빨간 라벨 app=catalog, Service에서 빨간 화살표 셋이 간다. 그 아래 점선 파드 10.1.0.12 준비 중, 라벨 app=catalog, 화살표 없음. 왼쪽 front 파드 10.1.0.3 라벨 app=front, 화살표 없음. 아래 주소 목록 10.1.0.8, 10.1.1.9, 10.1.2.4.](img/09/k8s09-label.svg)
**그림 3.** 라벨이 맞고 준비된 파드 셋만 목록에 올랐고 준비 중인 파드와 라벨이 다른 `front`는 빠졌어요.
{ .fig-cap }

준비 중인 파드를 빼는 까닭은 아직 요청을 받을 수 없어서예요. 프로그램을 띄우고 준비를 마치는 데 시간이 걸리거든요. 준비가 끝났는지는 파드에 적어 둔 확인 방법(프로브, [23편](23-probes.md))으로 알아요. 컨트롤러가 원하는 상태는 "라벨이 맞고 준비된 파드 전부"예요. 파드가 뜨고 내려갈 때마다 이 상태와 지금 목록을 비교해서 고쳐요.[^eps] 그래서 파드가 몇 번을 바뀌어도 Service 뒤에는 지금 요청을 받을 수 있는 파드만 서 있어요.

라벨은 여러 파드가 함께 다는 이름표라서 조심할 곳이 하나 있어요. 다른 프로그램의 파드에 실수로 `app=catalog`를 붙이면 그 파드도 목록에 올라 요청을 받아요. 서로 다른 묶음은 라벨이 겹치지 않게 지어요.

## 4. DNS가 Service 이름을 주소로 바꿔 줘요

이제 `10.96.0.20`은 바뀌지 않아요. 그래도 숫자 주소를 외워서 코드에 적기는 불편해요. 그래서 이름으로 불러요.

이름을 숫자 주소로 바꿔 주는 전화번호부를 **DNS**라고 해요([컴퓨터 13편](../computer/13-dns.md)). 쿠버네티스 안에도 DNS가 하나 돌고 Service를 만들면 그 이름이 저절로 올라가요. 파드도 처음부터 이 DNS에 묻도록 맞춰진 채로 떠요.[^dns] 그래서 `front`에는 `http://catalog`라고만 적어요. `front` 파드 안에서 이름을 물어보면 이렇게 답해요.

```text
$ nslookup catalog
Name:    catalog.default.svc.cluster.local
Address: 10.96.0.20
```

짧은 이름 `catalog`를 물었는데 긴 이름으로 늘려서 찾았어요.[^ns] 이제 요청이 가는 길이 다 이어졌어요. 아래 그림의 번호를 차례로 따라가 보세요.

![front 파드 안에 적은 주소 http://catalog. ① 빨간 화살표 catalog?가 위 DNS 표로 간다. DNS 표에 빨간 catalog 10.96.0.20, 그 아래 cart 10.96.0.31. ② 빨간 화살표 10.96.0.20이 돌아온다. ③ 빨간 화살표가 오른쪽 Service catalog 10.96.0.20으로 가고 Service에서 화살표가 파드 하나 10.1.2.4로 간다.](img/09/k8s09-dns.svg)
**그림 4.** `front`가 DNS에 `catalog`를 물어 `10.96.0.20`을 받고 Service가 그 요청을 준비된 파드에 넘겨요.
{ .fig-cap }

`front`는 DNS에서 `catalog`의 주소를 받아 Service로 보내요. Service는 라벨로 챙긴 목록에서 준비된 파드 하나에 넘겨요. 밤사이 파드가 몇 번 바뀌어도 `front`가 알아야 할 것은 이름 `catalog` 하나예요.

??? info "심화: Service 주소로 보낸 요청은 누가 파드로 넘기나요?"
    Service를 상자 하나로 그렸지만 `10.96.0.20`이 붙은 컴퓨터는 어디에도 없어요. 요청이 실제로 어떻게 파드에 닿는지 궁금할 때 보는 칸이에요.

    노드마다 kube-proxy라는 프로그램이 떠 있어요. kube-proxy는 Service와 그 주소 목록이 바뀌는 것을 지켜보다가 자기 노드에 규칙을 깔아요. "`10.96.0.20`의 80번으로 가는 요청은 목록의 파드 주소 가운데 하나의 8080번으로 바꿔 보내라"는 규칙이에요. 받는 주소를 바꿔 적는 일은 NAT([서버 네트워크 2편](../server-network/02-nat.md))와 같은 일이에요. 그래서 `front`가 Service 주소로 보내면 `front`가 도는 노드의 규칙이 요청을 붙잡아 파드 주소로 돌려 보내요. 기본 방식(iptables 모드)에서는 받을 파드를 무작위로 골라요.[^proxy]

    대표 주소를 만들지 않고 DNS가 뒤에 선 파드 주소를 모두 알려 주는 Service도 있어요. headless Service라고 하고 파드마다 이름이 정해진 StatefulSet([27편](27-statefulset.md))과 함께 써요.[^headless]

## 정리

쿠버네티스는 파드를 고쳐 쓰지 않고 새로 만들고 새 파드는 IP도 새로 받아요. 그래서 `front`가 `10.1.0.5`를 적어 두면 파드를 한 번 바꿔 끼우는 것만으로 요청이 막혀요.

그래서 `catalog` 파드들 앞에 Service를 세우고 바뀌지 않는 주소 `10.96.0.20`을 줘요. Service는 라벨 셀렉터 `app=catalog`로 파드를 고르고 컨트롤러가 라벨이 맞고 준비된 파드만 주소 목록에 올려요. DNS는 이름 `catalog`를 `10.96.0.20`으로 바꿔 줘요. 덕분에 `front`는 이름 하나로 지금 떠 있는 파드를 찾아가요.

파드를 찾아가는 길은 이어졌어요. 이제 파드가 노드의 CPU와 메모리를 얼마나 쓸지 정할 차례예요. 다음 편의 질문은 이거예요. 예약(requests)과 한도(limits)는 무엇이 다를까요?

### 새로 나온 말

- **Service**: 파드들 앞에 세우는 바뀌지 않는 이름과 주소. `catalog` 파드 앞의 `catalog`, `10.96.0.20`이에요.
- **라벨 셀렉터**(label selector): 라벨(파드에 붙이는 이름과 값으로 된 이름표)로 파드를 고르는 조건. Service `catalog`는 `app=catalog`가 붙고 준비된 파드를 골라 주소 목록에 올려요.
- **DNS**: 이름을 숫자 주소로 바꿔 주는 전화번호부. 쿠버네티스 안에서 `catalog`를 물으면 `10.96.0.20`을 알려 줘요.

[^podip]: 공식 문서는 파드가 오래 살지 않는 것이고 파드마다 자기 IP 주소를 받는다고 적어요. 지금 떠 있는 파드와 조금 지나서 떠 있는 파드가 다를 수 있다는 것이 Service가 필요한 까닭이에요. <https://kubernetes.io/docs/concepts/services-networking/service/>
[^svc]: Service 주소의 정식 이름은 cluster IP예요. 쿠버네티스 안에서만 닿는 주소예요. <https://kubernetes.io/docs/concepts/services-networking/service/>
[^label]: <https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/>
[^eps]: 공식 문서는 Service의 컨트롤러가 셀렉터에 맞는 파드를 계속 살펴서 EndpointSlice를 고친다고 적어요. 준비 확인이 실패한 파드는 목록에서 빠져요. <https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/>
[^dns]: kubelet(노드마다 떠서 파드를 띄우고 돌보는 프로그램)이 파드마다 DNS 설정을 맞춰 둬요. 짧은 이름이 긴 이름으로 늘어나는 규칙도 같은 문서에 있어요. <https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/>
[^ns]: 긴 이름 가운데 `default`는 쿠버네티스 네임스페이스(파드를 묶어 두는 구역) 이름이에요. 따로 정하지 않으면 `default`에 들어가요.
[^proxy]: <https://kubernetes.io/docs/reference/networking/virtual-ips/>
[^headless]: <https://kubernetes.io/docs/concepts/services-networking/service/#headless-services>
