# StatefulSet: 이름과 디스크를 지키는 파드

웹 서버 파드는 셋 가운데 아무 파드나 요청을 받아도 돼요. 하나가 사라지면 새 이름의 새 파드가 그 자리를 채우고 아무도 신경 쓰지 않아요. 데이터베이스 파드 셋은 사정이 달라요. 파드마다 자기 데이터가 든 디스크가 있어야 하고 다시 떠도 그 디스크를 찾아야 해요. 다른 프로그램은 그중 한 파드를 콕 집어 불러야 할 때도 있어요.

이 편의 질문은 하나예요. **파드가 다시 떠도 같은 이름과 같은 디스크를 받으려면 어떻게 해야 할까요?** 답을 미리 말하면 StatefulSet에 맡겨요. 파드에 `db-0`, `db-1`, `db-2`처럼 번호 붙은 이름을 주고 파드마다 디스크 신청서를 따로 만들어 두어서 다시 뜬 파드에 같은 이름과 같은 디스크를 줘요.

!!! abstract "이 글에서 알게 되는 것"
    1. Deployment는 파드에 아무렇게나 붙인 이름을 주고 디스크 신청서 한 장을 모든 파드가 같이 써요. 그래서 파드마다 자기 디스크를 가질 수 없어요.
    2. StatefulSet은 `db-0`, `db-1`, `db-2`처럼 번호 이름을 주고 파드마다 자기 신청서를 만들어요. 다시 뜬 파드는 같은 이름으로 같은 디스크를 다시 붙여요.
    3. 대표 주소 없이 파드 주소를 다 알려 주는 Service와 짝지으면 `db-0.db` 같은 파드별 이름이 생겨요. 파드는 0번부터 차례로 띄우고 큰 번호부터 내려요.

## 1. Deployment로 셋을 띄우면 디스크 한 장을 두고 막혀요

예시는 PostgreSQL을 띄운 데이터베이스 파드 `db`예요. 먼저 웹 서버처럼 Deployment(파드를 정한 개수만큼 늘 띄워 두는 매니페스트, [7편](07-reconcile-loop.md))로 `replicas: 3`을 적어 볼게요. 파드 템플릿에는 데이터 폴더를 PVC `db-data`에 잇는다고 적었어요. PVC는 필요한 디스크의 크기와 쓰는 방식을 적어 내는 신청서이고 `ReadWriteOnce`는 디스크를 한 번에 한 노드에만 붙인다는 뜻이에요([11편](11-persistent-volume.md)).

Deployment는 파드 셋을 같은 틀로 찍어 내요. 틀에 적힌 신청서는 `db-data` 한 장뿐이라 셋 모두 같은 디스크를 붙이려 해요. 아래 그림에서 파드와 디스크를 잇는 선을 보세요.

![노드 A, B, C에 파드 db-5d9c7f6b8-k2m8x, db-5d9c7f6b8-q7w3n, db-5d9c7f6b8-t5z9c가 하나씩 있다. 아래 디스크 PVC db-data. 노드 A 파드에서 디스크로 회색 선과 붙음. 노드 B와 C 파드에서 디스크로 빨간 점선과 빨간 가위표, 옆에 빨간 못 붙임.](img/27/k8s27-deploy.svg)
**그림 1.** 디스크는 노드 A에 붙었고 노드 B와 C의 파드는 같은 디스크를 붙이지 못해요.
{ .fig-cap }

노드 B와 C의 파드는 디스크가 이미 다른 파드에 쓰이고 있다는 이벤트(`Multi-Attach error`)를 남기고 디스크가 풀리기를 기다리기만 해요. 셋이 우연히 한 노드에 떴다면 붙기는 해요. 그래도 데이터베이스 셋이 데이터 파일 하나를 한꺼번에 고치면 파일이 망가져요. 그러니 파드마다 자기 디스크가 있어야 해요.

문제가 하나 더 있어요. 파드 이름 끝 `k2m8x`는 아무렇게나 붙은 글자라서 파드가 다시 뜨면 이름이 또 바뀌어요. 그러면 다시 뜬 파드에게 "네 디스크는 이거야"라고 이어 줄 끈이 없어요.

## 2. StatefulSet은 번호 이름을 주고 다시 떠도 같은 이름을 줘요

이름을 지켜 주는 매니페스트 종류가 따로 있어요. **StatefulSet**이에요.[^sts]

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db
spec:
  serviceName: db              # 짝이 되는 Service (4절)
  replicas: 3
  selector:
    matchLabels:
      app: db
  template:
    metadata:
      labels:
        app: db
    spec:
      containers:
      - name: postgres
        image: postgres:16
        volumeMounts:
        - name: data
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:        # 파드마다 PVC를 하나씩 찍어 낼 틀 (3절)
  - metadata:
      name: data
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 10Gi
```

StatefulSet은 자기 이름 `db` 뒤에 0부터 차례로 번호를 붙여 파드 이름을 지어요. 그래서 파드는 `db-0`, `db-1`, `db-2`예요. 이 가운데 `db-1`을 지워 볼게요.

```text
$ kubectl delete pod db-1
$ kubectl get pods
NAME   READY   STATUS    RESTARTS   AGE
db-0   1/1     Running   0          7m
db-1   1/1     Running   0          12s
db-2   1/1     Running   0          5m
```

새로 뜬 파드도 이름이 `db-1`이에요. StatefulSet 컨트롤러(원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램)의 원하는 상태는 "`db-0`, `db-1`, `db-2`가 떠 있다"예요. `db-1`이 빠졌으니 빈 자리 이름 그대로 다시 만들어요. Deployment였다면 `db-5d9c7f6b8-h8r2v`처럼 새 이름을 받았을 거예요.

## 3. 파드마다 자기 PVC를 만들고 다시 뜬 파드에 같은 PVC를 붙여요

이제 바뀌지 않는 이름에 디스크를 묶어요. 2절 매니페스트 맨 아래 `volumeClaimTemplates`는 신청서를 찍어 내는 틀이에요. StatefulSet은 파드를 만들 때마다 이 틀로 그 파드만의 PVC를 하나 만들어요.[^storage] 아래 그림에서 PVC 이름 끝과 파드 이름을 짝지어 보세요. 이 편에서 화살표는 "그다음에 생기는 것"을 뜻해요.

![왼쪽 volumeClaimTemplates 상자에 data, 10Gi. 화살표 셋이 파드 db-0, db-1, db-2로 가고 파드마다 빨간 선으로 빨간 PVC data-db-0, data-db-1, data-db-2가 이어진다.](img/27/k8s27-claims.svg)
**그림 2.** 틀 하나로 파드마다 PVC가 하나씩 생겼고 PVC 이름 끝이 파드 이름과 같아요.
{ .fig-cap }

PVC 이름은 틀 이름 `data`와 파드 이름 `db-1`을 이어 붙인 `data-db-1`이에요. 파드 이름이 바뀌지 않으니 PVC 이름도 바뀌지 않아요. 이 이름이 파드와 디스크를 잇는 끈이에요.

끈이 실제로 쓰이는 장면을 볼게요. 노드 B를 점검하려고 비웠더니 `db-1`이 내려가고 스케줄러가 새 `db-1`을 노드 C에 놓았어요. 아래 그림에서 빨간 선이 어디로 가는지 보세요.

![노드 A에 db-0, 노드 B에 흐린 db-1과 비움, 노드 C에 db-2와 빨간 새 db-1. 아래 디스크 data-db-0, data-db-1, data-db-2. 빨간 새 db-1에서 빨간 선이 빨간 data-db-1로 이어지고 옆에 빨간 다시 붙임.](img/27/k8s27-reattach.svg)
**그림 3.** 노드 C에 다시 뜬 `db-1`이 자기 디스크 `data-db-1`을 찾아 붙였어요.
{ .fig-cap }

새 `db-1`은 새 PVC를 만들지 않아요. `data-db-1`이 이미 있으니 그걸 다시 써요. 디스크를 노드 B에서 떼어 노드 C에 붙이는 일은 CSI 드라이버(디스크를 만들어 파드가 뜬 노드에 붙이는 플러그인, 11편)가 해요.

PVC는 파드보다 오래 남아요. 파드를 지우거나 파드 수를 줄여도 쿠버네티스는 PVC를 지우지 않아요. 따로 정하지 않으면 StatefulSet을 지워도 남아요.[^retain] 데이터를 실수로 잃지 않게 하려는 거예요. 파드 수를 다시 늘리면 돌아온 `db-2`가 예전 `data-db-2`를 그대로 붙여요.

`data-db-0`, `data-db-1`, `data-db-2`는 서로 다른 디스크예요. StatefulSet은 이 디스크들의 내용을 맞춰 주지 않아요. 셋의 데이터를 같게 맞추는 건 데이터베이스 프로그램이 할 일이에요. 한 파드가 쓰기를 먼저 받는 주 서버가 되고 나머지가 그 로그를 받아 따라 적는 복제본이 되는 식이에요([데이터베이스 8편](../database/08-replication-backup.md)).

## 4. 짝이 되는 Service로 파드마다 DNS 이름이 생겨요

주 서버가 `db-0`이라면 쓰기를 보내는 프로그램은 `db-0`을 콕 집어 찾아가야 해요. 보통 Service(파드들 앞에 세우는 바뀌지 않는 이름과 주소, [9편](09-service.md))는 대표 주소 하나로 받아서 파드 아무에게나 넘겨요. 그래서 `db-0` 하나를 골라 부를 수 없어요.

이럴 때는 대표 주소를 만들지 않는 Service를 짝으로 둬요. `clusterIP: None`을 적은 Service를 **headless Service**라고 해요.[^headless]

```yaml
apiVersion: v1
kind: Service
metadata:
  name: db
spec:
  clusterIP: None        # 대표 주소를 만들지 않아요
  selector:
    app: db
  ports:
  - port: 5432
```

StatefulSet의 `serviceName`에 이 Service 이름 `db`를 적으면 파드마다 파드 이름과 Service 이름을 점으로 이은 DNS 이름이 생겨요.[^dnsname] DNS는 이름을 숫자 주소로 바꿔 주는 전화번호부예요. 3절에서 `db-1`이 노드 C로 옮기기 전과 뒤를 보면 이래요.

```text
db-0.db  →  10.1.0.7
db-1.db  →  10.1.1.4     (노드 B에 있을 때)
db-1.db  →  10.1.2.11    (노드 C에 다시 뜬 뒤)
db-2.db  →  10.1.2.9
```

파드 주소는 다시 뜰 때 바뀌지만 DNS 이름은 파드 이름을 따라가요. 그래서 쓰기를 보내는 프로그램은 주소 대신 `db-0.db`라는 이름만 적어 두면 돼요.

누가 주 서버인지는 StatefulSet이 모르고 데이터베이스 설정이 정해요. 흔히 "0번이 주 서버"라고 적어 둬요.[^tutorial] 이름이 바뀌지 않아서 미리 적어 둘 수 있는 약속이에요.

## 5. 0번부터 차례로 띄우고 큰 번호부터 내려요

셋을 처음 띄울 때 `db-1`은 뜨자마자 주 서버 `db-0`에게서 지금까지의 데이터를 받아 와야 해요. `db-0`이 아직 안 떴다면 받아 올 곳이 없어요. 그래서 StatefulSet은 따로 정하지 않으면 파드를 차례로 띄워요.[^order] 아래 그림에서 위 줄과 아래 줄의 순서를 보세요.

![위 줄 빨간 늘릴 때: 빨간 db-0, 준비됨, db-1, 준비됨, db-2 순서로 빨간 화살표. 아래 줄 줄이거나 바꿀 때: db-2, 내림, db-1, 내림, db-0 순서.](img/27/k8s27-order.svg)
**그림 4.** 늘릴 때는 `db-0`부터 띄우고 줄이거나 바꿀 때는 `db-2`부터 해요.
{ .fig-cap }

위 줄에서는 `db-0`이 떠서 준비를 마쳐야 `db-1`을 만들어요. 준비는 요청을 받을 수 있게 된 상태예요. 앞 번호가 준비되지 않으면 다음 번호는 기다려요.

아래 줄은 거꾸로예요. 파드 수를 3에서 2로 줄이면 가장 큰 번호인 `db-2`를 내려요. 이미지를 바꿀 때도 하나씩 바꿔 끼우는데 순서가 `db-2`, `db-1`, `db-0`이에요.[^update] 바꾼 파드가 준비돼야 다음으로 넘어가서 새 이미지에 문제가 있으면 주 서버 `db-0`까지 가기 전에 멈춰요.

Deployment는 새 파드를 먼저 띄우고 옛 파드를 내렸어요([8편](08-rolling-update.md)). StatefulSet은 새 `db-2`와 옛 `db-2`가 같은 이름과 디스크를 한꺼번에 가질 수 없어서 옛 파드를 먼저 내려요. 그사이 그 자리는 잠깐 비어요.

??? info "심화: 순서를 기다리지 않거나 일부만 먼저 바꾸려면"
    파드끼리 순서가 상관없어서 빨리 띄우고 싶거나 새 이미지를 파드 하나에만 먼저 시험하고 싶을 때 보는 칸이에요.

    `podManagementPolicy`를 기본값 `OrderedReady`에서 `Parallel`로 바꾸면 파드를 한꺼번에 띄우고 한꺼번에 내려요. 이름과 디스크는 그대로 지켜 줘요. 이 칸은 띄우고 내릴 때만 영향을 주고 이미지를 바꿀 때의 순서는 바꾸지 않아요.[^order]

    바꿀 때 `partition`에 번호를 적으면 그 번호 이상인 파드만 새 모습으로 바꿔요. 2를 적으면 `db-2`만 바뀌고 `db-0`과 `db-1`은 옛 모습으로 남아요.[^update]

## 정리

Deployment로 데이터베이스 파드 셋을 띄우면 이름이 아무렇게나 붙고 디스크 신청서 한 장을 셋이 함께 붙이려다 막혀요. StatefulSet은 `db-0`, `db-1`, `db-2`처럼 번호 이름을 주고 다시 떠도 같은 이름을 줘요. `volumeClaimTemplates`로 파드마다 `data-db-1` 같은 자기 PVC를 만들어서 노드 C로 옮긴 `db-1`도 같은 디스크를 다시 붙여요. headless Service와 짝지으면 `db-0.db` 같은 이름으로 파드 하나를 콕 집어 불러요.

대가도 있어요. 파드는 0번부터 하나씩 준비되는 대로 띄우고 줄이거나 바꿀 때는 큰 번호부터 하나씩 내려서 Deployment보다 느리게 늘고 느리게 바뀌어요. 그래서 파드끼리 바꿔 써도 되는 웹 서버는 Deployment에, 파드마다 맡은 데이터가 다른 데이터베이스는 StatefulSet에 맡겨요.

`db` 파드는 노드 몇 대에만 떠 있었어요. 로그 수집 파드처럼 노드마다 꼭 하나씩 떠야 하는 파드도 있어요. 다음 [28편](28-daemonset.md)에서는 이런 파드를 어떻게 띄우는지 다뤄요.

### 새로 나온 말

- **StatefulSet**: 파드에 번호 이름을 주고 다시 떠도 같은 이름과 같은 디스크를 주는 매니페스트 종류. `db-1`을 지워도 `db-1`이 다시 떠서 `data-db-1`을 붙였어요.
- **headless Service**: 대표 주소를 만들지 않고 DNS가 뒤에 선 파드 주소를 알려 주는 Service. `clusterIP: None`인 `db`와 짝지어 `db-0.db`라는 이름이 생겼어요.

[^sts]: StatefulSet은 파드마다 바뀌지 않는 이름을 주고 다시 떠도 같은 이름을 줘요. 개수가 N이면 0부터 N-1까지 번호가 붙어요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/>
[^storage]: 같은 문서의 Stable Storage 절. `volumeClaimTemplates`에 적은 항목마다 파드 하나에 PVC 하나를 만들고 파드가 다른 노드에 다시 떠도 같은 PVC를 붙여요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#stable-storage>
[^retain]: 같은 문서의 PersistentVolumeClaim retention 절. `persistentVolumeClaimRetentionPolicy`로 StatefulSet을 지울 때와 파드 수를 줄일 때 PVC를 지울지 정해요. 따로 정하지 않으면 남겨 둬요(`Retain`). <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention>
[^headless]: <https://kubernetes.io/docs/concepts/services-networking/service/#headless-services>
[^dnsname]: 같은 StatefulSet 문서의 Stable Network ID 절. 짝이 되는 headless Service는 StatefulSet이 만들어 주지 않아서 따로 만들어 둬요. 긴 이름은 `파드 이름.Service 이름.네임스페이스.svc.cluster.local` 꼴이에요. 여기서 네임스페이스는 리눅스 네임스페이스와 다른 쿠버네티스 네임스페이스(파드를 묶어 두는 구역)예요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#stable-network-id>
[^tutorial]: 쿠버네티스 문서의 따라 하기 "Run a Replicated Stateful Application"은 MySQL을 StatefulSet으로 띄워요. 0번 파드가 쓰기를 받고 다른 파드는 앞 번호 파드에서 데이터를 받아 와 시작해요. <https://kubernetes.io/docs/tasks/run-application/run-replicated-stateful-application/>
[^order]: 같은 StatefulSet 문서의 Deployment and Scaling Guarantees, Pod Management Policies 절. 기본값 `OrderedReady`에서는 0번부터 차례로 만들고 앞 파드가 모두 떠서 준비돼야 다음을 만들어요. 줄일 때는 큰 번호부터 내려요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#deployment-and-scaling-guarantees>
[^update]: 같은 문서의 Rolling Updates 절. 큰 번호부터 작은 번호 쪽으로 하나씩 바꾸고 바꾼 파드가 준비돼야 다음으로 넘어가요. `partition`을 적으면 그 번호 이상인 파드만 바꿔요. <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#rolling-updates>
