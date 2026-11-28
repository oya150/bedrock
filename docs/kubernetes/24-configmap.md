# ConfigMap: 설정을 이미지 밖에 두기

빵집 주문 앱은 시험용 클러스터에서 먼저 돌려 보고 가게용 클러스터에 올려요. 그런데 장부 주소와 마감 시간이 이미지 안 설정 파일에 들어 있어서 두 곳에 올릴 이미지를 따로 만들었어요. 시험을 통과한 이미지와 가게에 올린 이미지가 서로 다른 이미지가 된 거예요. 이 글을 읽고 나면 설정을 이미지 밖으로 꺼내 ConfigMap에 두는 방법과 그 설정을 고칠 때 조심할 곳을 알게 돼요.

!!! abstract "이 글에서 알게 되는 것"
    1. 설정을 이미지에 넣으면 값이 다를 때마다 이미지를 새로 만들어요. ConfigMap에 꺼내 두면 이미지 하나를 어디서나 써요.
    2. 파드는 ConfigMap을 환경 변수나 파일로 받아요. 파일은 고치면 따라 바뀌지만 파드마다 바뀌는 때가 달라요.
    3. 설정을 바꿀 때는 새 이름의 ConfigMap을 만들어 파드를 교대시키면 하나씩 바뀌고 되돌리기도 돼요.

## 1. 설정을 이미지에 넣으면 값마다 이미지가 따로 생겨요

주문 처리 프로그램은 시작할 때 설정 파일 하나를 읽어요. 장부 주소, 마감 시간, 메뉴판이 그 안에 있어요. 처음에는 이 파일을 프로그램과 함께 이미지에 넣었어요.

[2편](02-image-layers.md)에서 이미지는 층을 겹친 틀이라고 했어요. 설정 파일도 그 가운데 한 층이 돼요. 시험용 클러스터는 시험용 장부를 봐야 하고 가게용은 진짜 장부를 봐야 해요. 그래서 맨 위 설정 층만 다른 이미지가 둘 생겨요. 아래 그림에서 두 이미지의 맨 위 층을 보세요.

![이미지 두 개가 나란히 쌓여 있다. 왼쪽 order:1-test, 오른쪽 order:1-shop. 아래 세 층 기반, 자바, 주문 처리는 같은 회색. 맨 위 설정 층은 빨갛고 왼쪽은 장부 ledger-test, 오른쪽은 장부 ledger.](img/24/k8s24-open.svg)
**그림 1.** 두 이미지는 아래 세 층이 같고 맨 위 설정 층만 달라요.
{ .fig-cap }

이렇게 하면 불편한 곳이 둘 있어요. 마감 시간 하나만 바꿔도 이미지를 새로 만들어 올려야 해요. 더 큰 문제는 시험한 것과 가게에 올린 것이 다른 이미지라는 점이에요. 시험용 이미지에서 잘 돌았다고 가게용 이미지도 잘 돈다는 보장은 없어요. 두 이미지를 만드는 사이에 무언가 달라졌을 수 있거든요.

그래서 설정을 이미지 밖으로 꺼내요. 이미지에는 프로그램만 두고 설정은 클러스터마다 따로 넣어 주면 이미지는 하나로 충분해요.

## 2. ConfigMap은 설정을 이름과 값으로 담아 두는 문서예요

꺼낸 설정을 담는 곳이 **ConfigMap**이에요. 쿠버네티스에 올려 두는 문서 하나에 이름과 값의 짝을 여러 개 적어요.[^cm] [8편](08-rolling-update.md) 끝에서 잠깐 본 ConfigMap이 이거예요. 그때 마감 시간을 넣어 둔 `order-config`도 ConfigMap이에요.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: order-config
data:
  CLOSE_TIME: "22:00"
  LEDGER_HOST: ledger
  menu.json: |
    {"크루아상": 3500, "식빵": 4000}
```

`data:` 아래 줄 하나가 짝 하나예요. 이름을 키라고 불러요. `CLOSE_TIME`처럼 짧은 값도 담고 `menu.json`처럼 파일 하나를 통째로 값에 담기도 해요. 아래 그림에서 세 키를 보세요.

![ConfigMap order-config 상자 안에 세 줄. CLOSE_TIME 22:00, LEDGER_HOST ledger, menu.json 줄은 빨갛고 값 자리에 여러 줄짜리 파일 모양 크루아상 3500, 식빵 4000.](img/24/k8s24-cm.svg)
**그림 2.** 키 셋 가운데 `menu.json`은 값이 파일 하나예요.
{ .fig-cap }

ConfigMap 하나에는 1MiB까지 담을 수 있어요.[^cm] 큰 자료를 넣는 곳은 못 돼요. 메뉴판 사진 같은 것은 [11편](11-persistent-volume.md)의 디스크에 둬요. 비밀번호도 여기 넣지 않아요. 비밀번호는 [17편](17-secret.md)의 Secret에 따로 둬서 저장할 때 잠그고 읽을 권한을 좁혀요.

## 3. 이미지는 하나로 두고 ConfigMap만 곳마다 달리 둬요

이제 시험용 클러스터와 가게용 클러스터에 같은 이름 `order-config`로 ConfigMap을 하나씩 올려요. 이름은 같고 안에 든 값만 달라요. 주문 처리 파드의 매니페스트는 "`order-config`를 읽어라"라고 이름만 적어요.

아래 그림에서 이미지와 두 ConfigMap을 보세요.

![가운데 위 이미지 order:1 하나에서 화살표 둘이 왼쪽 시험용 클러스터와 오른쪽 가게용 클러스터로 내려간다. 각 클러스터 안에 주문 처리 파드와 order-config. 시험용 order-config는 CLOSE_TIME 23:59, LEDGER_HOST ledger-test. 가게용은 CLOSE_TIME 22:00, LEDGER_HOST ledger. 두 LEDGER_HOST 줄이 빨갛다.](img/24/k8s24-envs.svg)
**그림 3.** 같은 이미지 `order:1`이 시험용에서는 `ledger-test`를, 가게용에서는 `ledger`를 봐요.
{ .fig-cap }

두 클러스터가 같은 매니페스트와 같은 이미지를 써요. 다른 것은 ConfigMap 하나뿐이에요. 시험을 통과한 `order:1`을 그대로 가게에 올리니 시험한 것과 가게에서 도는 것이 같은 이미지예요. 마감 시간을 바꿀 때도 이미지는 손대지 않고 ConfigMap만 고쳐요.

## 4. 짧은 값은 환경 변수로, 설정 파일은 파일로 받아요

ConfigMap에 넣은 값을 파드 안 프로그램이 받는 길은 둘이에요. 17편에서 Secret을 받던 두 길과 같아요. 환경 변수로 받거나 파일로 받아요. 환경 변수는 프로그램이 뜰 때 밖에서 넘겨받는 "이름=값" 쪽지예요.

아래 그림에서 키마다 어느 길로 들어가는지 보세요.

![왼쪽 order-config 상자에 CLOSE_TIME, LEDGER_HOST, menu.json. 위쪽 회색 화살표 둘이 오른쪽 주문 처리 컨테이너의 환경 변수 칸 CLOSE_TIME=22:00, LEDGER_HOST=ledger로 간다. 아래 빨간 화살표가 menu.json에서 컨테이너 안 파일 칸 /etc/order/menu.json으로 간다.](img/24/k8s24-inject.svg)
**그림 4.** 짧은 값 둘은 환경 변수로, `menu.json`은 컨테이너 안 파일로 들어가요.
{ .fig-cap }

환경 변수로 받을 때는 키를 하나씩 골라 받을 수도 있고 ConfigMap 전체를 한 번에 받을 수도 있어요. 파일로 받을 때는 ConfigMap을 컨테이너 안 폴더 하나에 붙여요. 그러면 키 하나가 파일 하나가 돼요. 키 이름이 파일 이름이고 값이 파일 내용이에요.[^use] 그래서 `/etc/order/` 폴더에 `menu.json` 파일이 생겨요.

어느 길로 받을지는 프로그램이 설정을 어떻게 읽느냐에 따라 정해요. 마감 시간처럼 짧은 값을 환경 변수로 읽는 프로그램이면 환경 변수로 줘요. 메뉴판처럼 긴 설정을 파일에서 읽는 프로그램이면 파일로 줘요. 둘을 섞어 써도 돼요.

## 5. 파일로 받은 값은 고치면 따라 바뀌지만 파드마다 때가 달라요

이제 ConfigMap을 고쳐 볼게요. 환경 변수로 받은 값은 고쳐도 떠 있는 파드에 닿지 않아요. 프로그램이 뜰 때 한 번 받은 쪽지라서예요. 이 일은 8편 그림 7에서 봤어요.

파일로 받은 값은 달라요. 크루아상 가격을 3500에서 3800으로 고쳤다고 해 볼게요. 노드마다 떠 있는 kubelet이 붙여 둔 ConfigMap이 바뀌었는지 때때로 확인하다가 파일 내용을 새 값으로 바꿔요.[^update] kubelet은 노드의 파드를 띄우고 돌보는 프로그램이에요.

그런데 kubelet은 노드마다 따로 일해요. 아래 그림에서 파드 셋의 파일이 바뀌는 때를 보세요.

![시간 줄 위에 주문 처리-1, -2, -3 세 줄. 왼쪽 끝 빨간 세로선 ConfigMap 고침. 줄마다 회색 막대 3500이 이어지다 서로 다른 자리에서 빨간 막대 3800으로 바뀐다. 셋이 섞여 있는 가운데 구간에 빨간 점선 테두리 섞임.](img/24/k8s24-update.svg)
**그림 5.** ConfigMap을 고친 다음 파드마다 파일이 바뀌는 때가 달라서 한동안 3500과 3800이 섞여요.
{ .fig-cap }

그 사이 손님은 주문할 때마다 크루아상 가격이 다르게 보일 수 있어요. Service가 주문을 어느 파드로 넘기느냐에 따라 달라지니까요([9편](09-service.md)).

빈틈이 하나 더 있어요. 파일이 바뀌어도 프로그램이 그 파일을 다시 읽어야 새 값을 써요. 아래 그림에서 파일과 프로그램의 메모리를 함께 보세요.

![주문 처리 컨테이너 상자 안 왼쪽 파일 /etc/order/menu.json 크루아상 3800, 오른쪽 프로그램 메모리 크루아상 3500이 빨갛다. 파일에서 메모리로 가는 회색 점선 화살표 옆에 시작할 때 한 번.](img/24/k8s24-memory.svg)
**그림 6.** 파일은 3800으로 바뀌었는데 시작할 때 한 번만 읽은 프로그램은 3500을 계속 써요.
{ .fig-cap }

많은 프로그램이 설정 파일을 시작할 때 한 번만 읽어요. 그러면 파일이 바뀌어도 그림 6처럼 옛 값을 써요. 결국 ConfigMap을 그 자리에서 고치면 어느 파드가 언제 새 값을 쓰는지 알기 어려워요.

## 6. 바꿀 때는 새 이름의 ConfigMap을 만들어 파드를 교대시켜요

8편에서는 `kubectl rollout restart`로 파드를 다시 교대시켰어요. 모든 파드가 새 값을 읽게 되니 5절의 섞임은 끝나요. 그래도 되돌리기가 남아요. 새 메뉴판에 오타가 있어서 앞 모습으로 돌아가고 싶다고 해 볼게요. `order-config` 내용은 이미 3800으로 덮어써서 옛 값이 어디에도 없어요. 8편의 `kubectl rollout undo`로 옛 파드 틀로 돌아가도 그 틀이 읽는 `order-config`는 새 내용이에요.

그래서 설정을 바꿀 때는 그 자리에서 고치지 않고 새 이름으로 하나 더 만들어요. 옛 것은 `order-config-1`, 새 것은 `order-config-2`예요. 그다음 파드 틀에 적힌 이름을 `order-config-2`로 바꿔요. 아래 그림에서 바뀐 이름과 지문을 보세요.

![왼쪽 위 order-config-1 상자 크루아상 3500, 오른쪽 위 빨간 order-config-2 상자 크루아상 3800. 아래 파드 템플릿 안 configMap 이름이 order-config-1에서 빨간 order-config-2로 바뀌었고 지문이 5f8b에서 빨간 a31e로 바뀐다. 옆에 롤링 업데이트.](img/24/k8s24-rename.svg)
**그림 7.** 틀에 적힌 ConfigMap 이름이 바뀌어서 지문도 바뀌고 롤링 업데이트가 시작돼요.
{ .fig-cap }

이름은 파드 틀 안의 글자예요. 그래서 틀의 지문이 바뀌고 8편에서 본 롤링 업데이트가 일어나요. 새 파드는 뜰 때부터 3800을 읽어요. 옛 파드는 하나씩 내려가요. [23편](23-probes.md)의 readiness 프로브가 있으면 새 파드가 준비된 다음에 옛 파드를 내려요. 섞이는 때가 교대하는 동안으로 줄고 언제 끝나는지도 보여요.

되돌리기도 돼요. 아래 그림에서 두 방법으로 되돌렸을 때 파드가 읽는 값을 비교해 보세요.

![가운데 점선으로 나뉜 두 칸. 왼쪽 같은 이름 덮어쓰기: order-config 3800 하나, rollout undo 화살표 아래 파드 3800 빨강과 ✗. 오른쪽 새 이름 만들기: order-config-1 3500과 order-config-2 3800 둘, order-config-1이 빨갛고 rollout undo 화살표 아래 파드 3500 빨강과 ✓.](img/24/k8s24-undo.svg)
**그림 8.** 새 이름으로 만들었으면 `undo` 한 번에 옛 틀이 `order-config-1`을 다시 읽어요.
{ .fig-cap }

옛 틀에는 `order-config-1`이라는 이름이 적혀 있고 그 ConfigMap은 그대로 남아 있어요. 그래서 되돌리면 3500으로 돌아가요. 옛 ConfigMap은 되돌릴 일이 없을 때까지 지우지 않고 둬요.

이렇게 쓰면 한 번 만든 ConfigMap은 고칠 일이 없어요. 그럴 때는 ConfigMap에 `immutable: true`를 적어 아예 못 고치게 잠가요. 누가 실수로 고치는 일을 막아 줘요. kubelet도 바뀌었는지 살필 필요가 없어서 API 서버가 할 일이 줄어요.[^immutable] 새 이름을 붙이는 일은 손으로 하기 번거로워요. kustomize 같은 도구는 내용으로 만든 해시를 이름 끝에 붙여서 내용이 바뀌면 이름도 저절로 바뀌게 해 줘요.[^kustomize]

## 정리

처음에는 장부 주소가 이미지 안에 있어서 시험용과 가게용 이미지를 따로 만들었어요. 설정을 ConfigMap으로 꺼내니 이미지는 `order:1` 하나로 충분해졌어요. 클러스터마다 같은 이름의 ConfigMap을 두고 값만 달리 적어요.

파드는 ConfigMap을 환경 변수나 파일로 받아요. 환경 변수는 뜰 때 한 번 받아서 고쳐도 그대로예요. 파일은 고치면 따라 바뀌지만 파드마다 바뀌는 때가 다르고 프로그램이 다시 읽어야 새 값을 써요.

그래서 설정을 바꿀 때는 `order-config-2`처럼 새 이름으로 만들고 파드 틀의 이름을 바꿔요. 그러면 롤링 업데이트로 파드가 하나씩 새 값으로 바뀌고 옛 ConfigMap이 남아 있어서 되돌리기도 돼요.

다음 [25편](25-jobs.md)에서는 끝나는 일을 맡기는 방법을 볼게요.

### 새로 나온 말

- **ConfigMap**: 설정을 이름과 값의 짝으로 담아 두는 쿠버네티스 문서. 이 글에서는 `order-config`에 마감 시간, 장부 주소, 메뉴판을 담았어요.
- **키**: ConfigMap 안 짝의 이름. `CLOSE_TIME`, `menu.json`이 키예요. 파일로 받으면 키 이름이 파일 이름이 돼요.
- **immutable**: ConfigMap을 못 고치게 잠그는 칸. 바꾸려면 새 이름으로 하나 더 만들어요.

[^cm]: ConfigMap은 비밀이 아닌 설정을 키와 값의 짝으로 담아요. 담을 수 있는 데이터는 1MiB를 넘지 못해요. 비밀값은 Secret에 두라고 적혀 있어요. <https://kubernetes.io/docs/concepts/configuration/configmap/>
[^use]: 환경 변수로 키 하나를 고르는 `configMapKeyRef`, 전체를 받는 `envFrom`, 폴더에 붙이는 볼륨 방식이 같은 문서와 아래 문서에 있어요. <https://kubernetes.io/docs/tasks/configure-pod-container/configure-pod-configmap/>
[^update]: 붙여 둔 ConfigMap이 바뀌면 kubelet이 주기적으로 확인하다가 파일을 새 값으로 바꿔요. 고친 순간부터 파일이 바뀌기까지 걸리는 시간은 kubelet 설정에 따라 달라요. 하위 경로(`subPath`)로 붙인 파일과 환경 변수는 바뀌지 않아요. <https://kubernetes.io/docs/concepts/configuration/configmap/#mounted-configmaps-are-updated-automatically>
[^immutable]: `immutable: true`인 ConfigMap은 고칠 수 없고 지우고 다시 만들어야 해요. 문서는 실수로 고치는 일을 막고 kubelet이 지켜보지 않아도 되어 API 서버 부담이 준다고 적어요. <https://kubernetes.io/docs/concepts/configuration/configmap/#configmap-immutable>
[^kustomize]: kustomize의 `configMapGenerator`는 내용으로 만든 해시를 이름 끝에 붙여요. 내용이 바뀌면 이름이 바뀌어서 파드 틀도 바뀌어요. <https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/>
