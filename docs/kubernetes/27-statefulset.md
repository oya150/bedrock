# StatefulSet: 이름과 디스크를 지키는 파드

빵집 주문 장부를 파드 셋으로 늘리려고 Deployment의 `replicas`를 3으로 바꿨어요. 그런데 새로 뜬 파드 둘은 디스크를 붙이지 못하고 멈춰 있어요. 이 글을 읽고 나면 데이터베이스처럼 파드마다 맡은 몫이 다른 프로그램을 쿠버네티스가 어떻게 띄우는지 알게 돼요. 이걸 알면 어떤 프로그램을 Deployment로 띄우고 어떤 프로그램을 StatefulSet으로 띄울지 고를 수 있어요.

!!! abstract "이 글에서 알게 되는 것"
    1. StatefulSet은 파드에 `ledger-0`, `ledger-1`처럼 번호 붙은 이름을 주고 파드가 다시 떠도 같은 이름을 줘요.
    2. 파드마다 자기 PVC를 따로 만들어 두고 다시 뜬 파드에 같은 PVC를 붙여요. headless Service와 짝지으면 파드마다 바뀌지 않는 DNS 이름도 생겨요.
    3. 파드는 0번부터 차례로 띄우고 내릴 때와 바꿀 때는 큰 번호부터 하나씩 해요.

## 1. Deployment로 장부 셋을 띄우면 디스크 하나를 두고 다퉈요

주문 장부는 빵집 주문을 적어 두는 데이터베이스예요. [11편](11-persistent-volume.md)에서 주문 장부 파드는 디스크 신청서인 PVC를 내고 실제 디스크인 PV를 받아 주문을 적었어요. 그 신청서에는 "한 노드에서 읽고 쓰기"(`ReadWriteOnce`)라고 적었고요. 노드는 파드가 도는 컴퓨터 한 대예요.

주문이 늘어서 장부 파드를 셋으로 늘리기로 했어요. 주문 처리 파드를 늘릴 때처럼 Deployment의 `replicas`를 3으로 바꿔요. Deployment는 파드를 몇 개, 어떤 모습으로 띄울지 적는 매니페스트예요([7편](07-reconcile-loop.md)). Deployment는 파드 셋을 모두 같은 틀로 찍어 내요. 그 틀에 적힌 디스크 신청서도 `ledger-data` 한 장뿐이에요.

아래 그림에서 파드 셋과 디스크를 잇는 선을 보세요.

![노드 A, B, C에 파드 ledger-6d4f-k2m8x, ledger-6d4f-q7w3n, ledger-6d4f-t5z9c가 하나씩 있다. 아래 디스크 PVC ledger-data. 노드 A 파드에서 디스크로 회색 선과 붙음. 노드 B, C 파드에서 디스크로 빨간 점선과 빨간 ✗, 옆에 빨간 못 붙임.](img/27/k8s27-deploy.svg)
**그림 1.** 디스크는 노드 A에 붙었고 노드 B와 C의 파드는 같은 디스크를 붙이지 못해요.
{ .fig-cap }

`ReadWriteOnce` 디스크는 한 번에 한 노드에만 붙어요. 노드 B와 C에 뜬 파드는 디스크가 풀리기를 기다리기만 해요. 같은 노드에 셋이 모두 떴다면 붙기는 해요. 그래도 데이터베이스 셋이 장부 파일 하나를 한꺼번에 고치면 장부가 엉망이 돼요.

장부 셋은 각자 자기 디스크가 있어야 해요. 문제가 하나 더 있어요. 파드 이름을 보세요. `ledger-6d4f-k2m8x`처럼 끝이 아무렇게나 붙어 있어요. 이 파드가 다시 뜨면 이름이 또 바뀌어요. 그러면 다시 뜬 파드에게 "네 디스크는 이거야"라고 이어 줄 끈이 없어요.

## 2. StatefulSet은 파드에 번호 이름을 주고 다시 떠도 같은 이름을 줘요

앞 절에서 막힌 곳은 이름이었어요. 이름이 매번 바뀌니 어느 파드가 어느 디스크의 주인인지 정할 수 없었어요.

쿠버네티스에는 이름을 지켜 주는 다른 매니페스트가 있어요. 이름을 `ledger`로, 개수를 3으로 적으면 파드 이름이 `ledger-0`, `ledger-1`, `ledger-2`가 돼요. StatefulSet 이름 뒤에 0부터 차례로 번호를 붙여요. 이 매니페스트를 **StatefulSet**이라고 해요.[^sts]

번호 이름은 파드가 다시 떠도 바뀌지 않아요. 아래 그림에서 왼쪽과 오른쪽의 새 파드 이름을 비교해 보세요.

![두 칸. 왼쪽 Deployment 칸: 흐린 ledger-6d4f-q7w3n(지워짐)에서 빨간 ledger-6d4f-h8r2v(새 파드)로 화살표, 아래 빨간 새 이름. 오른쪽 StatefulSet 칸: 흐린 ledger-1(지워짐)에서 빨간 ledger-1(새 파드)로 화살표, 아래 빨간 같은 이름.](img/27/k8s27-names.svg)
**그림 2.** Deployment의 새 파드는 새 이름을 받고 StatefulSet의 새 파드는 지워진 파드의 이름 `ledger-1`을 그대로 받아요.
{ .fig-cap }

StatefulSet의 컨트롤러가 원하는 상태는 "`ledger-0`, `ledger-1`, `ledger-2`가 떠 있다"예요. 컨트롤러는 원하는 상태와 지금 상태를 계속 비교해서 맞추는 일꾼이에요. `ledger-1`이 지워지면 빈 자리는 `ledger-1`이니까 같은 이름으로 다시 만들어요.

이제 파드마다 바뀌지 않는 이름이 생겼어요. 이 이름에 디스크를 묶어 볼게요.

## 3. 파드마다 자기 PVC를 찍어 내고 다시 뜬 파드에 같은 PVC를 붙여요

StatefulSet에는 PVC 한 장 대신 신청서 틀을 적어요. "이름은 `data`, 크기는 10Gi, 한 노드에서 읽고 쓰기"라고요. 이 틀을 `volumeClaimTemplates`라고 해요.[^storage] StatefulSet은 파드를 하나 만들 때마다 이 틀로 그 파드만의 PVC를 하나 만들어요.

아래 그림에서 PVC 이름 끝과 파드 이름을 짝지어 보세요.

![왼쪽 volumeClaimTemplates 상자에 data, 10Gi. 화살표 셋이 파드 ledger-0, ledger-1, ledger-2로 가고 파드마다 빨간 선으로 빨간 PVC data-ledger-0, data-ledger-1, data-ledger-2가 이어진다.](img/27/k8s27-claims.svg)
**그림 3.** 신청서 틀 하나로 파드마다 PVC가 하나씩 생겼고 PVC 이름 끝이 파드 이름과 같아요.
{ .fig-cap }

PVC 이름은 틀 이름과 파드 이름을 이어 붙여 지어요. `data`와 `ledger-1`을 이으면 `data-ledger-1`이에요. 파드 이름이 바뀌지 않으니 PVC 이름도 바뀌지 않아요. 이 이름이 파드와 디스크를 잇는 끈이에요.

끈이 실제로 어떻게 쓰이는지 그림 두 장으로 볼게요. 첫 장에서는 노드 B의 `ledger-1`이 지워졌어요.

![노드 A에 ledger-0, 노드 C에 ledger-2. 노드 B의 ledger-1은 흐리고 빨간 ✗와 빨간 지워짐. 아래 디스크 data-ledger-0, data-ledger-1, data-ledger-2가 각 노드 아래에 있고 ledger-1과 data-ledger-1 사이 선은 점선.](img/27/k8s27-reattach-1.svg)
**그림 4.** `ledger-1`이 지워졌어도 디스크 `data-ledger-1`은 남아 있어요.
{ .fig-cap }

컨트롤러는 `ledger-1`을 다시 만들어요. 이번에는 스케줄러가 노드 C를 골랐어요. 스케줄러는 새 파드를 놓을 노드를 고르는 쿠버네티스의 부품이에요([22편](22-scheduler.md)). 아래 그림에서 빨간 선이 어디로 가는지 보세요.

![같은 무대. 노드 C에 ledger-2 아래 빨간 ledger-1이 새로 떴고 빨간 선이 노드 B 아래의 빨간 data-ledger-1로 이어진다. 선 옆에 빨간 다시 붙임.](img/27/k8s27-reattach-2.svg)
**그림 5.** 노드 C에 다시 뜬 `ledger-1`이 자기 디스크 `data-ledger-1`을 찾아 붙였어요.
{ .fig-cap }

새 `ledger-1`은 새 PVC를 만들지 않아요. 이름이 `data-ledger-1`인 PVC가 이미 있으니 그걸 다시 써요. 디스크를 노드 B에서 떼어 노드 C에 붙이는 일은 11편에서 본 CSI 드라이버가 해요. [12편](12-longhorn.md)의 Longhorn처럼 어느 노드에서나 붙는 디스크라면 `ledger-1`은 어느 노드에 떠도 자기 장부를 이어 써요.

PVC는 파드보다 오래 남아요. 파드를 지우거나 파드 수를 줄여도 쿠버네티스는 PVC를 그대로 둬요. 따로 정하지 않으면 StatefulSet을 지워도 남아요.[^retain] 장부를 실수로 잃지 않게 하려는 거예요. 그래서 파드 수를 다시 늘리면 돌아온 파드가 예전 장부를 그대로 붙여요.

여기서 헷갈리기 쉬운 곳이 있어요. 12편의 Longhorn은 디스크 하나를 노드 셋에 복사했어요. 지금 장부 파드 셋은 디스크를 하나씩 따로 가졌어요. StatefulSet은 이 디스크들끼리 내용을 맞춰 주지 않아요. 장부 셋의 내용을 맞추는 일은 데이터베이스 프로그램이 스스로 해요.

## 4. headless Service와 짝지으면 파드마다 DNS 이름이 생겨요

데이터베이스를 셋으로 띄우면 흔히 한 파드만 쓰기를 받아요. 이 주인 파드가 주문을 적으면 나머지 둘은 주인에게서 받아 따라 적어요. 그래서 주문 처리 파드는 쓰기를 꼭 주인에게 보내야 해요. 주인이 `ledger-0`이라면 `ledger-0`을 찾아갈 주소가 있어야 해요.

[9편](09-service.md)에서 보통 Service는 대표 주소 하나로 받아서 파드 아무에게나 넘겼어요. 그래서 주인 하나를 골라 부를 수 없었어요. 대신 대표 주소 없이 파드 주소를 모두 알려 주는 headless Service가 있었어요. 9편에서 `ledger`를 물으면 `10.1.0.21`, `10.1.0.22`, `10.1.0.23`이 돌아왔죠.

StatefulSet에는 짝이 될 headless Service 이름을 적는 칸이 있어요. 그 칸에 `ledger`를 적으면 파드마다 자기 DNS 이름이 생겨요. 파드 이름과 Service 이름을 점으로 이어서 `ledger-0.ledger`가 돼요.[^dnsname] 이 headless Service는 StatefulSet이 만들어 주지 않으니 따로 만들어 둬야 해요.

아래 그림에서 번호를 ①부터 따라가 보세요.

![왼쪽 주문 처리 파드. ① 묻기 빨간 화살표가 DNS 표로 간다. DNS 표에는 빨간 ledger-0.ledger 10.1.0.21, ledger-1.ledger 10.1.0.22, ledger-2.ledger 10.1.0.23. ② 빨간 화살표가 돌아온다. ③ 쓰기 빨간 화살표가 오른쪽 빨간 ledger-0으로 간다. 그 아래 ledger-1, ledger-2.](img/27/k8s27-dns.svg)
**그림 6.** 주문 처리 파드가 `ledger-0.ledger`를 물어 주소를 받고 주인 `ledger-0`에 쓰기를 보내요.
{ .fig-cap }

파드 IP는 StatefulSet에서도 다시 뜰 때마다 바뀔 수 있어요. 하지만 DNS 이름은 파드 이름을 따라가요. `ledger-0`이 다시 떠서 새 IP를 받으면 `ledger-0.ledger`는 새 IP를 가리켜요. 그래서 주문 처리 파드는 IP 대신 `ledger-0.ledger`라는 이름만 적어 두면 돼요.

누가 주인인지는 데이터베이스 프로그램이 정해요. StatefulSet은 주인을 모르고 이름과 디스크만 지켜 줘요. 흔히 "0번이 주인"이라고 데이터베이스 설정에 적어 둬요.[^tutorial] 이름이 바뀌지 않으니 이런 약속을 미리 적어 둘 수 있어요.

## 5. 0번부터 차례로 띄우고 큰 번호부터 내려요

장부 셋을 처음 띄우는 장면을 떠올려 봐요. `ledger-1`은 뜨자마자 주인 `ledger-0`에게서 지금까지의 주문을 받아 와야 해요. 그런데 `ledger-0`이 아직 안 떴다면 받아 올 곳이 없어요.

그래서 StatefulSet은 따로 정하지 않으면 파드를 차례로 띄워요.[^order] 아래 그림에서 위 줄과 아래 줄의 순서를 비교해 보세요.

![위 줄 빨간 늘릴 때: 빨간 ledger-0(1번째) → 준비 ✓ → ledger-1(2번째) → 준비 ✓ → ledger-2(3번째), 화살표 빨강. 아래 줄 줄일 때 · 바꿀 때: ledger-2(1번째) → 다 내림 → ledger-1(2번째) → 다 내림 → ledger-0(3번째).](img/27/k8s27-order.svg)
**그림 7.** 늘릴 때는 `ledger-0`부터 띄우고 줄이거나 바꿀 때는 `ledger-2`부터 해요.
{ .fig-cap }

위 줄에서는 `ledger-0`이 떠서 준비를 마쳐야 `ledger-1`을 만들어요. 준비는 9편에서 본 것처럼 요청을 받을 수 있게 된 상태예요. `ledger-1`이 준비돼야 `ledger-2`를 만들고요. 앞 번호가 준비되지 않으면 다음 번호는 기다려요.

아래 줄은 거꾸로예요. 파드 수를 3에서 2로 줄이면 가장 큰 번호인 `ledger-2`를 내려요. 이미지를 바꿀 때도 [8편](08-rolling-update.md)처럼 하나씩 바꿔 끼우는데 순서는 `ledger-2`, `ledger-1`, `ledger-0`이에요.[^update] 앞 파드가 새 모습으로 준비돼야 다음 파드로 넘어가요. 주인 `ledger-0`은 맨 나중에 손대요. 바꾼 이미지에 문제가 있으면 주인까지 가기 전에 멈출 수 있어요.

8편의 Deployment는 새 파드를 하나 먼저 띄우고 옛 파드를 내렸어요. StatefulSet은 그렇게 할 수 없어요. 새 `ledger-2`와 옛 `ledger-2`가 같은 이름과 같은 디스크를 한꺼번에 가질 수는 없으니까요. 그래서 옛 파드를 먼저 내리고 같은 이름으로 새 파드를 띄워요. 그사이 그 파드는 잠깐 비어요.

## 6. 파드마다 맡은 몫이 다를 때 StatefulSet을 써요

StatefulSet이 늘 나은 건 아니에요. 아래 그림의 질문 두 개를 위에서부터 따라가 보세요.

![맨 위 파드끼리 바꿔 써도 되나요? 예 → Deployment. 아니요(빨강) → 파드마다 자기 디스크가 있나요? 아니요 → StatefulSet. 예(빨강) → 빨간 StatefulSet + 신청서 틀.](img/27/k8s27-decide.svg)
**그림 8.** 바꿔 쓸 수 없는 파드가 자기 디스크까지 가지면 StatefulSet에 신청서 틀을 함께 적어요.
{ .fig-cap }

먼저 "파드끼리 바꿔 써도 되나요?"를 물어요. 주문 처리 파드는 셋 가운데 누가 받아도 결과가 같아요. 이런 파드는 Deployment가 더 가벼워요. 새 파드를 먼저 띄우고 바꿔 끼울 수 있어요. 순서를 기다리지 않아서 빨리 늘고 빨리 바뀌어요.

주문 장부처럼 주인이 정해져 있거나 파드마다 들고 있는 데이터가 다르면 바꿔 쓸 수 없어요. 그다음 "파드마다 자기 디스크가 있나요?"를 물어요. 있으면 StatefulSet에 신청서 틀을 함께 적어요. 디스크 없이 이름과 순서만 필요한 프로그램도 있어요. 서로를 이름으로 부르며 한 덩어리로 도는 프로그램이 그래요. 그때는 신청서 틀 없이 StatefulSet만 써요.

??? info "심화: 순서를 기다리지 않게 할 수도 있나요?"
    StatefulSet에는 파드를 띄우는 방식을 고르는 칸(`podManagementPolicy`)이 있어요. 기본값 `OrderedReady`는 이 글에서 본 대로 앞 번호가 준비될 때까지 기다려요. `Parallel`로 바꾸면 파드를 한꺼번에 띄우고 한꺼번에 내려요. 이름과 디스크는 그대로 지켜 줘요. 파드끼리 순서가 상관없는 프로그램이라면 이쪽이 빨리 떠요. 이 칸은 띄우고 내릴 때만 영향을 주고 이미지를 바꿀 때의 순서는 바꾸지 않아요.[^order]

    바꿀 때 일부 파드만 먼저 바꿔 보고 싶으면 `partition`이라는 칸에 번호를 적어요. 예를 들어 2를 적으면 번호가 2 이상인 `ledger-2`만 새 모습으로 바꾸고 `ledger-0`과 `ledger-1`은 옛 모습으로 둬요.[^update]

## 정리

Deployment로 장부 파드 셋을 띄우면 파드 이름이 아무렇게나 붙고 디스크 신청서 한 장을 셋이 함께 붙이려다 막혀요. StatefulSet은 파드에 `ledger-0`, `ledger-1`, `ledger-2`처럼 번호 이름을 주고 다시 떠도 같은 이름을 줘요.

신청서 틀 `volumeClaimTemplates`로 파드마다 `data-ledger-1` 같은 자기 PVC를 만들어요. 노드 C에 다시 뜬 `ledger-1`은 같은 이름의 PVC를 찾아 다시 붙여요. headless Service `ledger`와 짝지으면 `ledger-0.ledger` 같은 DNS 이름이 생겨서 주문 처리 파드가 주인에게 쓰기를 보낼 수 있어요.

파드는 0번부터 하나씩 준비되는 대로 띄우고 줄이거나 바꿀 때는 큰 번호부터 해요. 이름과 디스크를 지키는 대신 Deployment보다 느리게 늘고 느리게 바뀌어요.

장부 파드는 노드 몇 대에만 떠 있어요. 다음 [28편](28-daemonset.md)에서는 노드마다 꼭 하나씩 떠야 하는 파드를 볼게요.

### 새로 나온 말

- **StatefulSet**: 파드에 번호 이름을 주고 다시 떠도 같은 이름과 같은 디스크를 주는 매니페스트. 장부 파드 `ledger-0`, `ledger-1`, `ledger-2`를 띄웠어요.
- **volumeClaimTemplates**: StatefulSet에 적는 디스크 신청서 틀. 파드마다 `data-ledger-0` 같은 PVC를 하나씩 만들어요.
- **순서 번호**: StatefulSet 파드 이름 끝의 0, 1, 2. 띄우는 순서와 내리는 순서를 정해요.
- **파드 DNS 이름**: headless Service와 짝지은 StatefulSet 파드마다 생기는 이름. `ledger-0.ledger`는 IP가 바뀌어도 `ledger-0`을 가리켜요.

[^sts]: 쿠버네티스 문서 "StatefulSets". StatefulSet은 파드마다 바뀌지 않는 이름을 주고 다시 떠도 같은 이름을 줘요. 개수가 N이면 파드마다 0부터 N-1까지 번호가 붙어요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/>
[^storage]: 같은 문서의 Stable Storage 절. `volumeClaimTemplates`에 적은 항목마다 파드 하나에 PVC 하나를 만들어요. 파드가 노드를 옮겨 다시 떠도 같은 PVC를 붙여요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#stable-storage>
[^retain]: 같은 문서의 PersistentVolumeClaim retention 절. `persistentVolumeClaimRetentionPolicy`로 StatefulSet을 지울 때와 파드 수를 줄일 때 PVC를 지울지 정해요. 둘 다 따로 정하지 않으면 남겨 둬요(`Retain`). 이 칸은 쿠버네티스 버전에 따라 쓸 수 없을 수도 있어요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention>
[^dnsname]: 같은 문서의 Stable Network ID 절. 파드 DNS 이름은 `파드 이름.Service 이름.네임스페이스.svc.cluster.local` 꼴이에요. 여기서 네임스페이스는 리눅스 네임스페이스와 다른 쿠버네티스 네임스페이스(파드를 묶어 두는 구역)예요. 짝이 되는 headless Service는 사용자가 만들어야 해요. 짧은 이름이 긴 이름으로 늘어나는 규칙은 9편 심화에서 봤어요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#stable-network-id>
[^tutorial]: 쿠버네티스 문서의 따라 하기 "Run a Replicated Stateful Application"은 MySQL을 StatefulSet으로 띄워요. 0번 파드가 쓰기를 받는 주인이고 다른 파드는 앞 번호 파드에서 데이터를 받아 와 시작해요. <https://kubernetes.io/docs/tasks/run-application/run-replicated-stateful-application/>
[^order]: 같은 StatefulSet 문서의 Deployment and Scaling Guarantees, Pod Management Policies 절. 기본값 `OrderedReady`에서는 0번부터 차례로 만들고 앞 파드가 모두 떠서 준비돼야 다음을 만들어요. 줄일 때는 큰 번호부터 내려요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#deployment-and-scaling-guarantees>
[^update]: 같은 문서의 Rolling Updates 절. 큰 번호부터 작은 번호 쪽으로 하나씩 바꾸고 바꾼 파드가 준비돼야 다음으로 넘어가요. `partition`을 적으면 그 번호 이상인 파드만 바꿔요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#rolling-updates>
