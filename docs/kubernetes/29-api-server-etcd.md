# API 서버와 etcd: 모든 상태가 모이는 곳

쿠버네티스 안에서는 여러 부품이 함께 일해요. 사람은 매니페스트를 고치고 컨트롤러는 파드 수를 맞추고 스케줄러는 파드를 놓을 노드를 골라요. 노드마다 도는 프로그램은 파드를 띄워요. 이들이 저마다 따로 기록을 들고 있으면 금세 서로 다른 말을 해요. 둘이 같은 것을 거의 함께 고치면 한쪽이 고친 것이 사라질 수도 있어요.

이 편의 질문은 하나예요. **여러 부품이 같은 클러스터 상태를 함께 고치는데 어떻게 한 가지로 맞을까요?** 답을 미리 말하면 모든 부품이 한 창구를 거쳐요. 상태는 한 저장소에 모여요. 늦게 온 고침은 번호로 거절하고 저장소 여러 대 가운데 과반이 적어야 확정해요.

!!! abstract "이 글에서 알게 되는 것"
    1. 쿠버네티스의 부품은 서로 직접 말하지 않고 모두 API 서버를 거쳐요. 상태는 모두 저장소 하나(etcd)에 모이고 거기에 닿는 건 API 서버뿐이에요.
    2. 물건을 고칠 때마다 번호(resourceVersion)가 바뀌어요. 옛 번호를 보고 고친 요청은 거절되니 남이 고친 것을 모르고 덮어쓰지 않아요.
    3. etcd는 여러 대 가운데 과반이 받아 적어야 확정해요. 세 대면 한 대가 죽어도 계속 적어요.

## 1. 모든 부품은 API 서버를 거쳐요

예시는 웹 서버 Deployment `web`이에요. 이미지는 `nginx:1.25`이고 파드 셋을 띄워요. Deployment는 파드를 몇 개, 어떤 모습으로 띄울지 적는 매니페스트예요([7편](07-reconcile-loop.md)). 사람이 `kubectl apply -f web.yaml`을 치면 파드가 뜨기까지 이런 일이 일어나요. `kubectl`은 쿠버네티스를 다루는 명령 도구예요.

```text
kubectl      → API 서버: Deployment web을 replicas: 3으로 적어 주세요
컨트롤러      → API 서버: web 파드 셋을 만들어 주세요
스케줄러      → API 서버: 이 파드는 node-b에 두세요
kubelet(B)   ← API 서버: node-b에 둘 파드가 생겼어요 → 컨테이너를 띄움
```

컨트롤러는 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램이에요([7편](07-reconcile-loop.md)). 스케줄러는 새 파드를 놓을 노드를 고르는 부품이에요([22편](22-scheduler.md)). kubelet은 노드마다 떠서 파드를 띄우고 돌보는 프로그램이에요. 네 줄 모두 상대가 API 서버예요. 스케줄러는 kubelet에게 말하지 않고 고른 결과를 API 서버에 적어요. kubelet은 API 서버에서 자기 노드에 놓인 파드를 읽어 가요. 아래 그림에서 선이 어디로 모이는지 보세요.

![점선 상자 컨트롤 플레인 안에 스케줄러, 컨트롤러, API 서버, 빨간 etcd 원통. 상자 밖 오른쪽에 kubelet · 노드 A, kubelet · 노드 B, kubectl. 모든 부품이 회색 선으로 API 서버와 이어지고 API 서버와 etcd만 빨간 굵은 선으로 이어진다.](img/29/k8s29-hub.svg)
**그림 1.** 모든 선이 API 서버로 모이고 etcd에 닿는 선은 API 서버에서 나간 하나뿐이에요.
{ .fig-cap }

API 서버, 스케줄러, 컨트롤러와 그림 아래 저장소처럼 클러스터 전체를 다스리는 부품을 묶어 **컨트롤 플레인**이라고 해요. 보통 파드를 돌리는 노드와 떨어진 컴퓨터에 둬요.

창구가 하나라서 확인도 한곳에서 해요. API 서버는 요청마다 세 가지를 본 다음에야 저장소에 적어요. 누가 보냈는지 보고 그 사람에게 그 일을 할 권한이 있는지 봐요([18편](18-least-privilege.md)). 마지막으로 정해 둔 규칙에 맞는지 봐요.[^access]

## 2. 상태는 모두 etcd에 모여요

그림 1 아래 원통이 **etcd**예요. 쿠버네티스가 아는 모든 상태를 적어 두는 저장소예요. 키와 값을 짝지어 적고 키는 폴더 경로처럼 생겼어요. 안을 열어 키만 보면 이런 꼴이에요.[^etcdkey]

```text
/registry/deployments/default/web
/registry/replicasets/default/web-6b7d9f5c4
/registry/pods/default/web-6b7d9f5c4-q2kzn
/registry/secrets/default/db-password
```

키는 물건 종류와 이름으로 지어요. 값에는 매니페스트에 적은 원하는 상태와 지금 상태가 함께 들어 있어요. 파드가 어느 노드에 놓였는지도, Secret 값도 여기에 있어요. Secret을 저장할 때 암호화하는 설정이 지키는 곳도 이 저장소예요([17편](17-secret.md)).

etcd를 읽고 쓰는 부품은 API 서버 하나예요.[^arch] 다른 부품은 etcd가 어디 있는지 몰라도 돼요. 모두가 같은 창구로 같은 저장소를 보니 스케줄러가 본 파드와 kubelet이 본 파드가 같아요. 질문의 앞 절반은 이렇게 풀려요.

## 3. 옛 번호를 보고 고친 요청은 거절돼요

남은 건 둘이 거의 함께 고칠 때예요. etcd는 무엇이든 하나 고칠 때마다 번호를 올리고 물건마다 마지막으로 고친 때의 번호가 붙어요. 쿠버네티스는 이 번호를 **resourceVersion**이라고 불러요.[^rv] `kubectl get deployment web -o yaml`로 읽으면 이 번호도 함께 와요.

```yaml
metadata:
  name: web
  resourceVersion: "4101"
spec:
  replicas: 3
```

터미널 두 개에서 이 내용을 각자 `web.yaml`로 받았다고 해 볼게요. 터미널 1은 `replicas`를 5로, 터미널 2는 이미지를 `nginx:1.26`으로 고쳐서 `kubectl replace -f web.yaml`로 보내요. 터미널 1이 먼저 닿아 적히고 번호는 4102가 됐어요. 터미널 2의 파일에는 아직 `replicas: 3`과 `"4101"`이 적혀 있어요. 이대로 적으면 터미널 1이 올린 5가 3으로 돌아가요. API 서버가 하는 확인을 파이썬으로 흉내 내면 이래요.

```python
store = {"web": (4101, {"replicas": 3, "image": "nginx:1.25"})}   # 이름 → (번호, 내용)
revision = 4101                                  # 무엇이든 고칠 때마다 하나씩 올려요

def replace(name, seen_rv, spec):
    global revision
    rv, _ = store[name]
    if seen_rv != rv:                            # 읽은 다음에 누가 고쳤어요
        return f"409 Conflict (지금은 {rv})"
    revision += 1
    store[name] = (revision, spec)
    return f"고침 → {revision}"

print(replace("web", 4101, {"replicas": 5, "image": "nginx:1.25"}))   # 고침 → 4102
print(replace("web", 4101, {"replicas": 3, "image": "nginx:1.26"}))   # 409 Conflict (지금은 4102)
```

아래 그림에서 빨간 요청이 무엇을 기준으로 고쳤는지 보세요. 이 편의 화살표는 요청이 가는 길이에요.

![왼쪽 위 터미널 1 읽음 4101, 왼쪽 아래 빨간 터미널 2 읽음 4101. 오른쪽 API 서버 web 4101 → 4102. 터미널 1에서 API 서버로 검은 화살표, 위에 ① 4101 기준 replicas: 5, 끝에 고침. 터미널 2에서 빨간 화살표, 아래 ② 4101 기준 image: nginx:1.26, 끝에 빨간 가위표와 409 Conflict.](img/29/k8s29-conflict.svg)
**그림 2.** 둘 다 4101을 보고 고쳤지만 먼저 온 쪽이 4102로 적히자 4101 기준으로 고친 쪽은 거절됐어요.
{ .fig-cap }

실제로 터미널 2는 이런 답을 받아요.[^conflict]

```text
Error from server (Conflict): error when replacing "web.yaml": Operation cannot be fulfilled on deployments.apps "web": the object has been modified; please apply your changes to the latest version and try again
```

거절받은 쪽은 4102를 다시 읽어 그 위에 이미지를 고쳐 보내면 돼요. 그러면 `replicas: 5`와 `nginx:1.26`이 함께 남아요. 컨트롤러들도 이렇게 일해서 남이 고친 것을 모르고 덮어쓰지 않아요.

## 4. etcd는 과반이 받아 적어야 확정해요

모든 상태가 etcd에 모이니 etcd가 든 컴퓨터가 고장 나면 클러스터가 아무것도 기억하지 못해요. 그래서 etcd는 보통 세 대나 다섯 대를 서로 다른 컴퓨터에 띄우고 같은 내용을 나눠 적어요. 여러 대가 한 내용을 지니는 방법은 합의예요. 합의로 뽑힌 리더 한 대가 쓰기를 받아 나머지에 보내고 과반이 받아 적은 뒤에 확정해요. 과반은 전체의 절반이 넘는 수로 세 대면 두 대예요([분산 시스템 7편](../distributed/07-consensus.md)).[^raft] 아래 세 칸에서 받아 적은 대수를 세어 보세요.

![세 칸. 첫 칸 etcd-1, etcd-2, etcd-3 모두 체크, 아래 3/3 확정. 둘째 칸 etcd-3이 회색이고 가위표, 아래 2/3 확정. 빨간 셋째 칸 etcd-2와 etcd-3이 회색이고 가위표, etcd-1만 빨간 체크, 아래 빨간 1/3 쓰기 멈춤.](img/29/k8s29-quorum.svg)
**그림 3.** 한 대가 죽어도 두 대가 적으니 과반이고 두 대가 죽으면 한 대만 남아 쓰기가 멈춰요.
{ .fig-cap }

한 대라도 남았는데 왜 멈출까요? 세 대가 둘과 하나로 갈라져 양쪽이 저마다 적으면 상태가 두 벌이 돼요. 과반은 한쪽만 가질 수 있어서 과반을 가진 쪽만 적게 하면 상태는 늘 한 벌이에요([분산 시스템 8편](../distributed/08-partition-choice.md)). 같은 까닭으로 네 대는 잘 쓰지 않아요. 네 대의 과반은 세 대라서 세 대일 때처럼 한 대까지만 죽어도 돼요.[^faq]

etcd가 쓰기를 멈추면 API 서버도 새로 적지 못해요. 그래서 운영할 때는 API 서버도 여러 대 띄우고 etcd 내용을 정해 둔 때마다 백업 파일로 떠 둬요.[^backup]

??? info "심화: API 서버나 etcd가 멈추면 파드도 멈추나요?"
    점검이나 고장으로 컨트롤 플레인이 잠깐 멈출 때 무엇이 계속 도는지 알고 싶으면 보는 칸이에요. 이미 떠 있는 컨테이너는 노드 위에서 그대로 돌아요. 컨테이너가 죽으면 그 노드의 kubelet이 이미 받아 둔 파드 정보로 다시 켜요. Service로 가는 요청도 노드마다 깔아 둔 규칙을 따라가요([9편](09-service.md)).

    API 서버를 거쳐야 하는 일은 모두 멈춰요. `kubectl`은 연결할 수 없다는 답만 받아요. 컨트롤러는 볼 곳이 없어서 파드가 사라져도 다시 채우지 못하고 새 파드도 뜨지 못해요. 그사이 노드가 고장 나면 그 노드의 파드는 돌아오지 않아요.

## 정리

`kubectl`, 컨트롤러, 스케줄러, kubelet은 서로 직접 말하지 않고 모두 API 서버를 거쳐요. API 서버는 요청을 확인한 다음 etcd에 적어요. etcd에 닿는 부품은 API 서버 하나예요. 모두가 같은 저장소를 보니 상태는 한 벌이에요.

둘이 같은 물건을 거의 함께 고치면 resourceVersion이 막아요. 물건을 고칠 때마다 번호가 바뀌어서 옛 번호를 보고 고친 요청은 409 Conflict로 거절되고 다시 읽어 고쳐 보내야 해요. etcd는 여러 대 가운데 과반이 받아 적어야 확정하니 세 대면 한 대가 죽어도 계속 적고 갈라져도 상태가 두 벌이 되지 않아요.

[30편](30-node-failure.md)에서는 노드 한 대가 통째로 죽는 경우를 봐요. 노드 한 대가 갑자기 꺼지면 그 노드의 파드는 어떻게 다른 노드로 옮겨 갈까요?

### 새로 나온 말

- **컨트롤 플레인**: API 서버, etcd, 스케줄러, 컨트롤러처럼 클러스터 전체를 다스리는 부품 묶음. 모든 부품이 그 가운데 API 서버를 거쳐 이야기했어요.
- **etcd**: 쿠버네티스의 모든 상태를 키와 값으로 적어 두는 저장소. `/registry/deployments/default/web` 키에 Deployment `web`이 적혀 있어요.
- **resourceVersion**: 물건을 고칠 때마다 바뀌는 번호. 4101을 보고 고친 요청은 4102가 된 다음에 와서 거절됐어요.

[^access]: 쿠버네티스 문서 "Controlling Access to the Kubernetes API". 요청은 인증, 권한 확인, 승인 제어(admission control)를 차례로 지나요. 승인 제어는 요청에 기본값을 채우거나 규칙에 어긋난 요청을 거절해요. <https://kubernetes.io/docs/concepts/security/controlling-access/>
[^etcdkey]: 키 앞부분은 보통 `/registry`로 시작하고 설정에 따라 달라요. 키 가운데 `default`는 쿠버네티스 네임스페이스(파드를 묶어 두는 구역)의 이름이에요. 값은 사람이 읽는 글자 대신 쿠버네티스가 정한 형식으로 적혀요.
[^arch]: 쿠버네티스 문서 "Cluster Architecture". etcd는 클러스터의 모든 데이터를 담는 키-값 저장소이고 API 서버가 컨트롤 플레인의 앞문 노릇을 해요. <https://kubernetes.io/docs/concepts/architecture/>
[^rv]: 쿠버네티스 문서 "Kubernetes API Concepts"의 Resource versions 절. 번호처럼 보여도 크기로 비교하지 말고 같은지만 보라고 적어요. <https://kubernetes.io/docs/reference/using-api/api-concepts/#resource-versions>
[^conflict]: 낡은 resourceVersion으로 보낸 고침은 409 Conflict 답을 받아요. 이 방식을 낙관적 동시성 제어라고 해요. <https://kubernetes.io/docs/reference/using-api/api-concepts/>
[^raft]: etcd는 Raft라는 합의 알고리즘으로 리더 한 대를 뽑고 과반이 받아 적은 쓰기만 확정해요. <https://etcd.io/docs/latest/learning/why/>
[^faq]: etcd FAQ. 대수가 n이면 (n-1)/2대까지 잃어도 돼서 홀수 대수를 권해요. <https://etcd.io/docs/latest/faq/>
[^backup]: 쿠버네티스 문서 "Operating etcd clusters for Kubernetes". 스냅샷으로 백업하고 되살리는 방법이 있어요. <https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/>
