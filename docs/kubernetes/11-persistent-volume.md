# PV와 PVC: 파드가 사라져도 남는 디스크

쿠버네티스에서 파드(함께 뜨는 컨테이너 묶음)는 자주 사라지고 새로 떠요. 설정을 바꾸거나 노드(파드가 올라가는 컴퓨터 한 대)를 비우면 새 파드로 바뀌어요. 웹 서버라면 상관없어요. 그런데 데이터베이스 파드가 새로 뜰 때마다 데이터가 사라진다면 쓸 수가 없어요.

이 편의 질문은 하나예요. **파드는 사라지는데 데이터는 어디에 둘까요?** 답을 미리 말하면 파드 바깥의 디스크에 둬요. 파드 쪽은 "이만큼 필요해요"라는 신청서만 내고 실제 디스크를 만들어 노드에 붙이는 일은 플러그인이 맡아요.

!!! abstract "이 글에서 알게 되는 것"
    1. 컨테이너 안에 쓴 파일은 파드와 함께 사라져요. 남아야 하는 데이터는 파드 바깥 디스크에 두고 새 파드가 그 디스크를 다시 붙여요.
    2. 파드 쪽은 디스크 신청서(PVC)에 크기와 쓰는 방식만 적어요. 쿠버네티스가 맞는 디스크(PV)를 짝지어 주고 없으면 새로 만들게 해요.
    3. 디스크를 만들고 파드가 뜬 노드에 붙이는 건 저장 장치마다 있는 플러그인(CSI 드라이버)이에요. 한 노드에만 붙는 디스크는 파드가 옮기면 떼어서 옮겨 붙여요.

## 1. 컨테이너 안에 쓴 파일은 파드와 함께 사라져요

예시는 PostgreSQL을 띄운 데이터베이스 파드 `db`예요. Deployment가 지키고 있어서 파드가 사라지면 새 파드를 띄워요. 컨트롤러(원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램, [7편](07-reconcile-loop.md))가 하는 일이에요. `db`에 테이블 `notes`를 만들고 행 셋을 넣은 다음 파드를 지워 볼게요.

```text
$ kubectl exec db-6c8f94d7b5-k2x7p -- psql -U postgres -tAc "SELECT count(*) FROM notes"
3
$ kubectl delete pod db-6c8f94d7b5-k2x7p
$ kubectl exec db-6c8f94d7b5-p9r4m -- psql -U postgres -tAc "SELECT count(*) FROM notes"
ERROR:  relation "notes" does not exist
```

새 파드에는 테이블이 없어요. PostgreSQL은 데이터를 컨테이너 안 폴더 `/var/lib/postgresql/data`에 파일로 적었어요. 컨테이너 안의 파일은 그 컨테이너가 있는 동안만 있어요.[^volumes] 새 파드는 이미지(컨테이너를 만드는 틀, [2편](02-image-layers.md))에서 처음 상태로 시작하는데 틀에는 `notes`가 없어요. 아래 그림에서 두 파드의 폴더를 비교해 보세요.

![왼쪽 파드 db 상자 안 폴더 /var/lib/postgresql/data에 notes 행 셋. 빨간 화살표 지우고 새로 뜸. 오른쪽 빨간 새 파드 db 상자 안 같은 폴더는 빨간 점선 빈칸.](img/11/k8s11-lost.svg)
**그림 1.** 새로 뜬 파드의 폴더는 비어 있어요.
{ .fig-cap }

파드는 언제든 새것으로 바뀌어요. 그래서 남아야 하는 데이터는 파드와 상관없이 남는 곳에 둬야 해요.

## 2. 파드 바깥 디스크에 두면 새 파드가 다시 붙여요

방법은 데이터 폴더를 파드 바깥의 디스크로 잇는 거예요. 디스크는 전원이 꺼져도 내용이 남는 저장 장치예요([컴퓨터 5편](../computer/05-where-computers-remember.md)). PostgreSQL은 여전히 `/var/lib/postgresql/data`에 적어요. 그 폴더가 실제로는 바깥 디스크로 이어져 있을 뿐이에요. 파드 매니페스트에는 이렇게 적어요.

```yaml
    volumeMounts:
    - name: data
      mountPath: /var/lib/postgresql/data   # 이 폴더를
  volumes:
  - name: data
    persistentVolumeClaim:
      claimName: db-data                    # db-data라는 디스크에 이어요
```

이제 파드를 지우면 디스크는 남아요. 아래 그림에서 새 파드가 같은 디스크에 이어진 빨간 선을 보세요.

![왼쪽 위 흐린 지운 파드 db에서 회색 점선이 가운데 아래 디스크로 간다. 디스크 안에 notes 행 셋. 오른쪽 위 빨간 새 파드 db에서 빨간 굵은 선이 같은 디스크로 이어지고 옆에 빨간 다시 붙임.](img/11/k8s11-outside.svg)
**그림 2.** 파드가 지워져도 디스크는 남고 새 파드가 같은 디스크를 다시 붙여서 `notes`의 세 행을 읽어요.
{ .fig-cap }

이렇게 파드와 따로 사는 디스크를 쿠버네티스에서는 **PV**(PersistentVolume)라고 불러요.[^pv] 그런데 매니페스트에는 디스크가 어느 저장 장치에 있는지 적지 않았어요. `db-data`라는 이름만 적었어요. 이 이름은 무엇일까요?

## 3. PVC에 크기와 쓰는 방식만 적어 내요

도서관 사물함을 떠올려 보세요. 신청서에 "큰 사물함 하나"라고 적어 내면 어느 층 몇 번인지는 도서관이 골라 줘요. 쿠버네티스도 이렇게 해요. 앱을 띄우는 쪽은 신청서만 내요.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: db-data
spec:
  accessModes: ["ReadWriteOnce"]   # 한 노드에서 읽고 쓰기
  resources:
    requests:
      storage: 10Gi                # 10기비바이트
```

이 디스크 신청서가 **PVC**(PersistentVolumeClaim)예요. `db-data`는 이 신청서의 이름이었어요. 신청서가 들어오면 쿠버네티스의 컨트롤러가 이미 있는 PV 가운데 조건에 맞는 것을 찾아 짝지어요. 5Gi짜리와 20Gi짜리 PV가 있다면 5Gi는 작아서 빠지고 20Gi짜리와 짝이 돼요. 짝은 하나 대 하나라서 짝지은 PV는 다른 신청서가 가져가지 못해요.[^pv]

짝을 찾으면 신청서 상태가 `Bound`가 돼요. 예를 들면 이래요. 열 몇 개는 뺐어요.

```text
$ kubectl get pvc
NAME      STATUS   VOLUME         CAPACITY   ACCESS MODES   STORAGECLASS
db-data   Bound    pvc-0b6e2c1a   10Gi       RWO            standard
```

이렇게 나누면 앱을 띄우는 쪽은 저장 장치를 몰라도 돼요. 같은 매니페스트를 저장 장치가 다른 클러스터에 그대로 올려도 신청서만 맞으면 디스크를 받아요. 다만 맞는 PV를 누군가 미리 만들어 둬야 한다는 빈틈이 남아요. 맞는 PV가 없으면 신청서는 `Pending`으로 기다리기만 해요.

## 4. 맞는 PV가 없으면 CSI 드라이버가 새로 만들어요

미리 만들어 두지 않고 신청서가 들어올 때 디스크를 새로 만들 수도 있어요. 그러려면 "어떤 디스크를 누가 만들지"를 적어 둔 종류표가 있어야 해요. 이 종류표가 StorageClass예요. 위 출력의 `STORAGECLASS` 열에 적힌 `standard`가 그 이름이에요. 신청서에 종류를 적지 않으면 기본으로 정해 둔 StorageClass를 써요.[^dynamic]

종류표의 "누가 만들지" 칸에 적힌 쪽이 **CSI 드라이버**예요. 저장 장치마다 디스크를 만들고 붙이는 방법이 달라서 쿠버네티스가 다 알 수는 없어요. 그래서 쿠버네티스는 CSI라는 약속만 정해 두고 저장 장치 쪽이 그 약속을 알아듣는 플러그인을 만들어 붙여요.[^csi] 이 플러그인이 CSI 드라이버예요. 아래 그림에서 번호를 차례로 따라가 보세요.

![왼쪽 위 PVC db-data 10Gi. ① 화살표가 아래 StorageClass standard로, ② 화살표가 CSI 드라이버로, ③ 화살표가 저장 장치 안 빨간 새 디스크로 간다. ④ 화살표가 위 빨간 PV 10Gi로 올라가고 PV와 PVC가 빨간 굵은 선 짝으로 이어진다.](img/11/k8s11-dynamic.svg)
**그림 3.** 신청서 한 장에서 시작해 새 디스크가 생기고 PV로 올라와 신청서와 짝지어져요.
{ .fig-cap }

① 쿠버네티스가 신청서에 맞는 StorageClass를 찾아요. ② 거기 적힌 CSI 드라이버에게 10Gi짜리 디스크를 만들라고 해요. ③ CSI 드라이버가 저장 장치에 디스크를 만들어요. ④ 그 디스크가 PV로 올라오고 신청서와 짝지어져요. 이 일을 동적 프로비저닝이라고 불러요.[^dynamic] 앱 쪽은 여전히 신청서 한 장만 냈어요.

## 5. 디스크는 파드가 뜬 노드에 붙고 파드를 따라 옮겨요

PV가 생겼다고 끝은 아니에요. 디스크는 저장 장치에 있고 파드는 어느 노드에서 돌아요. 파드가 노드 A에 뜨면 CSI 드라이버가 디스크를 노드 A에 붙이고 컨테이너의 `/var/lib/postgresql/data` 폴더에 이어 줘요.[^csi]

이번에는 노드 A를 점검하려고 비웠어요. 노드 A의 `db`는 내려가고 새 `db`가 노드 B에 떴어요. 신청서에 적은 `ReadWriteOnce`는 디스크를 한 번에 한 노드에만 붙인다는 뜻이에요.[^rwo] 그래서 CSI 드라이버는 먼저 노드 A에서 디스크를 떼고 그다음 노드 B에 붙여요. 아래 그림에서 앞뒤를 비교해 보세요.

![두 장면. 왼쪽 앞: 노드 A 안 파드 db와 아래 디스크가 굵은 선으로 이어짐, 노드 B는 비어 있음. 오른쪽 뒤: 노드 A는 흐리고 안에 빨간 비움, 노드 A의 흐린 db에서 디스크로 가던 선은 회색 점선, 노드 B 안 빨간 새 파드 db와 디스크가 빨간 굵은 선으로 이어지고 빨간 A에서 떼고 B에 붙임.](img/11/k8s11-move.svg)
**그림 4.** 노드 A를 비우자 디스크를 A에서 떼어 새 파드가 뜬 B에 붙였어요.
{ .fig-cap }

새 파드는 같은 폴더에서 같은 세 행을 읽어요. 파드는 노드를 옮겨 다니고 디스크는 그 파드를 따라가요. 계획해서 비울 때 이야기예요. 노드가 갑자기 답하지 않으면 디스크를 바로 떼지 못하고 기다리는데 그 까닭은 [30편](30-node-failure.md)에서 봐요.

`ReadWriteOnce`는 노드 하나를 기준으로 막아서 같은 노드에 뜬 파드 여럿은 함께 쓸 수 있어요. 여러 노드에서 함께 쓰는 `ReadWriteMany`도 있는데 저장 장치가 그렇게 쓰도록 만들어져 있어야 해요.[^rwo] 데이터베이스는 보통 파드 하나가 자기 디스크를 혼자 쓰니 `ReadWriteOnce`면 충분해요.

??? info "심화: 신청서를 지우면 디스크도 사라지나요?"
    PV에는 짝이 풀렸을 때 할 일이 적혀 있어요. 이름은 반납 정책(reclaim policy)이에요. `Delete`면 PV와 실제 디스크를 함께 지우고 `Retain`이면 데이터를 남겨 두고 사람이 정리하기를 기다려요. 동적 프로비저닝으로 만든 PV는 StorageClass의 정책을 물려받는데 따로 적지 않으면 `Delete`예요. 잃으면 안 되는 데이터라면 정책부터 확인해요.[^reclaim]

    파드가 쓰는 중인 PVC는 지워도 바로 사라지지 않아요. 그 PVC를 쓰는 파드가 모두 없어질 때까지 지우기를 미뤄요.[^reclaim] 파드만 지우면 PVC와 PV는 그대로 남아요.

## 정리

컨테이너 안에 쓴 파일은 파드와 함께 사라져요. 그래서 남아야 하는 데이터는 파드 바깥 디스크인 PV에 두고 새 파드가 그 디스크를 다시 붙여요. 앱 쪽은 크기와 쓰는 방식만 적은 PVC 한 장을 내고 쿠버네티스가 맞는 PV를 짝지어 줘요. 맞는 게 없으면 StorageClass에 적힌 CSI 드라이버가 새 디스크를 만들어요.

CSI 드라이버는 파드가 뜬 노드에 디스크를 붙여요. `ReadWriteOnce` 디스크는 한 노드에만 붙어서 노드 A를 비우면 A에서 떼어 B에 붙여요.

이 편에서는 저장 장치를 노드 바깥의 상자 하나로 그렸어요. 바깥 저장 장치가 없고 노드마다 꽂힌 디스크만 있다면 노드 하나가 고장 날 때 디스크도 함께 멈춰요. 다음 편에서는 이 물음을 다뤄요. Longhorn은 디스크 하나를 어떻게 여러 노드에 나눠 둘까요?

### 새로 나온 말

- **PV**(PersistentVolume): 파드와 따로 사는 디스크. 파드를 지워도 `notes`의 세 행이 남아 있던 디스크예요.
- **PVC**(PersistentVolumeClaim): 필요한 디스크의 크기와 쓰는 방식을 적어 내는 신청서. `db-data`에 10Gi, `ReadWriteOnce`를 적었어요.
- **CSI 드라이버**: 저장 장치에 디스크를 만들고 파드가 뜬 노드에 붙이는 플러그인. `db-data` 디스크를 노드 A에서 떼어 노드 B에 붙였어요.

[^volumes]: 쿠버네티스 문서 "Volumes". 컨테이너가 멈추거나 다시 시작하면 그동안 만들고 고친 파일을 잃고 깨끗한 상태로 시작해요. <https://kubernetes.io/docs/concepts/storage/volumes/>
[^pv]: 쿠버네티스 문서 "Persistent Volumes". PV는 파드와 따로 사는 저장 공간이고 PVC는 저장 공간을 달라는 요청이에요. 짝은 하나 대 하나이고 맞는 PV가 없으면 PVC는 짝 없이 남아요. <https://kubernetes.io/docs/concepts/storage/persistent-volumes/>
[^dynamic]: 쿠버네티스 문서 "Dynamic Volume Provisioning". StorageClass마다 디스크를 만들 플러그인(provisioner)을 적어요. 기본 StorageClass를 정해 두면 종류를 적지 않은 PVC에 그 이름이 붙어요. <https://kubernetes.io/docs/concepts/storage/dynamic-provisioning/>
[^csi]: CSI(Container Storage Interface)는 여러 저장 장치를 컨테이너에 내주도록 정한 표준 약속이에요. CSI 드라이버는 쿠버네티스에 들어 있지 않아서 클러스터를 관리하는 사람이 따로 설치해요. <https://kubernetes.io/docs/concepts/storage/volumes/#csi>
[^rwo]: 쿠버네티스 문서 "Persistent Volumes"의 Access Modes 절. 파드 하나만 쓰게 하려면 `ReadWriteOncePod`도 있어요. <https://kubernetes.io/docs/concepts/storage/persistent-volumes/#access-modes>
[^reclaim]: 쿠버네티스 문서 "Persistent Volumes"의 Reclaiming, Storage Object in Use Protection 절. <https://kubernetes.io/docs/concepts/storage/persistent-volumes/#reclaiming>
