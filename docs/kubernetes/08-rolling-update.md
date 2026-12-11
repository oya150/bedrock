# 롤링 업데이트: 설정 한 줄에 파드가 모두 바뀌는 까닭

웹 서버 파드 셋의 매니페스트(원하는 상태를 적은 문서)에서 로그를 얼마나 자세히 남길지 정하는 줄 하나를 고쳐 보냈어요. 잠시 뒤 목록을 보니 떠 있던 파드 3개가 모두 처음 보는 이름으로 바뀌어 있어요. 한꺼번에 바뀌지도 않았어요. 하나씩 차례로 바뀌었어요.

이 편의 질문은 하나예요. **설정 한 줄 바꿨는데 왜 파드가 전부 다시 뜰까요?** 답을 미리 말하면 그 줄이 파드를 찍어 내는 틀 안에 있어서예요. 틀이 바뀌면 틀의 지문이 바뀌고 쿠버네티스는 새 틀로 만든 파드를 하나씩 바꿔 끼워요.

!!! abstract "이 글에서 알게 되는 것"
    1. 파드는 매니페스트 안의 틀(파드 템플릿)로 찍어 내요. 떠 있는 파드는 틀을 따라 고쳐지지 않아서 틀이 바뀌면 파드를 새로 만들어요.
    2. 틀 안의 줄을 하나라도 바꾸면 틀의 지문(해시)이 `7c9d`에서 `5f8b`로 바뀌고 새 지문의 파드 묶음이 생겨요. 틀 밖의 개수만 바꾸면 지문이 그대로라 있던 파드도 그대로예요.
    3. 새 파드를 하나 띄우고 옛 파드를 하나 내리기를 되풀이해서 바꿔 끼워요(롤링 업데이트). 그래서 바꾸는 동안에도 파드 3개가 늘 요청을 받아요.

## 1. 한 줄을 고쳤더니 파드가 모두 새 이름이 됐어요

예시는 Deployment `web`이에요. Deployment는 파드를 몇 개, 어떤 모습으로 띄울지 적는 매니페스트 종류예요([7편](07-reconcile-loop.md)). 웹 서버 프로그램은 로그를 얼마나 자세히 남길지를 환경 변수 `LOG_LEVEL`로 받아요. 환경 변수는 프로그램이 뜰 때 밖에서 넘겨받는 이름과 값의 짝이에요. 이 값을 `info`에서 `warn`으로 고쳤어요.

```yaml
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: web
        image: nginx:1.25
        env:
        - name: LOG_LEVEL
          value: warn        # info에서 고친 줄
```

`kubectl apply`로 보내고 1분쯤 지나 목록을 봤어요.

```text
$ kubectl get pods
NAME             READY   STATUS    RESTARTS   AGE
web-5f8b-a3k9d   1/1     Running   0          40s
web-5f8b-h6q2s   1/1     Running   0          25s
web-5f8b-z7c4p   1/1     Running   0          9s
```

고치기 전 파드는 `web-7c9d-m8x1z`, `web-7c9d-p2v6x`, `web-7c9d-w8n3m`이었어요. 지금은 셋 다 처음 보는 이름이고 가운데 글자도 `7c9d`에서 `5f8b`로 달라졌어요. 나이(AGE)는 40초, 25초, 9초라서 하나씩 차례로 떴다는 걸 알 수 있어요. 왜 전부 새로 떴는지부터 볼게요.

## 2. 파드는 파드 템플릿이라는 틀로 찍어 내요

위 매니페스트에서 `template:` 아래를 보세요. 파드에 띄울 이미지와 넘길 환경 변수가 적혀 있어요. 파드 3개는 모두 이 부분 하나를 보고 똑같이 만들어요. 이렇게 파드를 찍어 내는 틀을 **파드 템플릿**(Pod template)이라고 해요.[^tpl] 아래 그림에서 틀 안과 틀 밖을 나눠 보세요.

![왼쪽 문서. 맨 위 replicas: 3 줄 옆에 회색 글씨 틀 밖. 그 아래 template: 상자가 빨간 테두리로 둘러져 있고 안에 image: nginx:1.25와 LOG_LEVEL: info. 상자 아래 빨간 글씨 파드 템플릿. 상자에서 화살표 셋이 오른쪽 파드 세 개 web-7c9d-m8x1z, web-7c9d-p2v6x, web-7c9d-w8n3m으로 간다.](img/08/k8s08-template.svg)
**그림 1.** `template:` 아래 틀 하나로 파드 3개를 똑같이 찍어 내고 개수 `replicas`는 틀 밖에 있어요.
{ .fig-cap }

몇 개를 띄울지 적은 `replicas: 3`은 틀 밖에 있어요. 틀은 파드 하나가 어떤 모습인지만 말하고 개수는 말하지 않아요.

그럼 틀을 고치면 떠 있는 파드도 따라 고쳐지면 되지 않을까요? 파드는 만든 다음에 바꿀 수 있는 줄이 아주 적어요. 환경 변수는 바꿀 수 없는 줄이에요.[^podupdate] 그래서 틀이 바뀌면 새 틀로 파드를 새로 만들어요. 남은 일은 쿠버네티스가 틀이 바뀐 것을 알아채는 거예요.

## 3. 틀이 바뀌면 지문이 바뀌고 새 ReplicaSet이 생겨요

쿠버네티스는 틀을 해시해서 짧은 글자를 얻어요. 해시는 값을 넣으면 정해진 글자나 숫자를 내주는 계산이에요. 같은 값엔 늘 같은 결과가 나오고 조금만 달라도 거의 늘 전혀 다른 결과가 나와요([알고리즘 9편](../algorithms/09-hash.md)). 이 편에서는 틀을 해시해서 얻은 글자를 틀의 지문이라고 부를게요. 파이썬으로 흉내 내 볼게요.

```python
import hashlib, json

def fingerprint(template):
    text = json.dumps(template, sort_keys=True)            # 틀을 글자로 펼쳐서
    return hashlib.sha256(text.encode()).hexdigest()[:10]  # 해시의 앞 10글자

old = {"image": "nginx:1.25", "env": {"LOG_LEVEL": "info"}}
new = {"image": "nginx:1.25", "env": {"LOG_LEVEL": "warn"}}

print(fingerprint(old))     # 86713de858
print(fingerprint(new))     # 335236025b
print(fingerprint(old))     # 86713de858  같은 틀은 늘 같은 지문
```

`info`를 `warn`으로 바꾼 것뿐인데 지문은 한 글자도 겹치지 않아요. 쿠버네티스는 다른 해시 계산을 쓰지만 성질은 같아요.[^hash] 이 편에서는 지문을 네 글자로 줄여서 고치기 전 틀은 `7c9d`, 고친 틀은 `5f8b`라고 적을게요.

Deployment를 맡은 컨트롤러는 지문마다 파드 묶음을 하나씩 만들어요. 컨트롤러는 원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램이에요([7편](07-reconcile-loop.md)). 이 묶음도 자기 지문의 파드를 정한 개수만큼 지키는 작은 컨트롤러예요. 모자라면 채우고 넘치면 지워요. 이 묶음을 **ReplicaSet**이라고 해요. 아래 그림의 위아래 두 줄을 비교해 보세요.

![위아래 두 줄. 윗줄 파드 템플릿 LOG_LEVEL: info에서 화살표가 지문 7c9d로, 다시 ReplicaSet web-7c9d 상자로 간다. 상자 안 파드 셋. 아랫줄 파드 템플릿의 빨간 LOG_LEVEL: warn에서 화살표가 빨간 지문 5f8b로, 다시 빨간 테두리 빈 상자 ReplicaSet web-5f8b로 간다. 상자 안 파드 0개.](img/08/k8s08-hash.svg)
**그림 2.** `LOG_LEVEL`이 `warn`이 되자 지문이 `7c9d`에서 `5f8b`로 바뀌고 빈 ReplicaSet `web-5f8b`가 새로 생겼어요.
{ .fig-cap }

옛 묶음 `web-7c9d`가 지키던 파드 3개는 그대로 남아 있어요. 새 지문 `5f8b`의 묶음은 아직 없으니 Deployment 컨트롤러가 새로 만들어요. 그리고 새 묶음은 3개로 늘리고 옛 묶음은 0개로 줄여 가요. 교대가 끝난 뒤 묶음 목록은 이래요.

```text
$ kubectl get replicasets
NAME       DESIRED   CURRENT   READY   AGE
web-5f8b   3         3         3       1m
web-7c9d   0         0         0       2d
```

묶음 이름과 그 안 파드 이름에는 지문이 붙어요. 1절에서 이름 가운데 글자가 `7c9d`에서 `5f8b`로 바뀐 까닭이 이거예요. 틀 안이면 이미지든 환경 변수든 어느 줄을 바꿔도 지문이 바뀌고 파드는 새 묶음으로 모두 옮겨 가요.

## 4. 틀 밖의 개수만 바꾸면 있던 파드는 그대로예요

고치기 전으로 돌아가서 이번에는 틀 밖의 `replicas`만 3에서 5로 바꿔 보낸다고 해 볼게요. 틀이 그대로니까 지문도 `7c9d` 그대로예요. 새 묶음은 생기지 않고 같은 묶음의 원하는 개수만 5로 바뀌어요. 아래 그림에서 두 경우를 비교해 보세요.

![두 칸. 왼쪽 replicas: 3 → 5: 지문 7c9d 그대로, ReplicaSet web-7c9d 안에 보통 파드 셋과 빨간 새 파드 둘. 오른쪽 LOG_LEVEL: info → warn: 지문 7c9d → 빨간 5f8b, ReplicaSet web-7c9d는 흐린 회색 파드 셋, 옆에 빨간 ReplicaSet web-5f8b 안에 빨간 파드 셋.](img/08/k8s08-scale.svg)
**그림 3.** 개수를 바꾸면 같은 묶음이 2개를 더 띄우고 틀 안을 바꾸면 새 묶음이 생겨요.
{ .fig-cap }

개수를 바꿀 때는 원래 파드 3개를 그대로 두고 2개만 더 띄워요. 개수를 바꾸는 일은 교대를 일으키지 않아요.[^trigger] 그래서 무엇을 바꾸기 전에 그 줄이 `template:` 안인지 먼저 보면 파드가 모두 새로 뜰지 미리 알 수 있어요.

## 5. 새 파드를 하나 띄우고 옛 파드를 하나 내리며 바꿔 끼워요

이제 하나씩 바뀐 까닭이 남았어요. 편의점 근무 교대를 떠올려 보세요. 다음 근무자가 와서 계산대에 선 다음에 앞 근무자가 퇴근해요. 그래서 교대하는 동안에도 계산대가 비지 않아요. Deployment도 이렇게 바꿔 끼워요. 새 파드를 하나 띄우고 그 파드가 준비되면 옛 파드를 하나 내리기를 되풀이해요. 이 교대를 **롤링 업데이트**(rolling update)라고 해요.

파드 3개를 바꾸는 동안 두 묶음의 파드 수는 이렇게 바뀌어요.

```text
옛 web-7c9d   새 web-5f8b      요청 받는 파드 / 떠 있는 파드
3             0                3 / 3
3             1 (준비 중)       3 / 4      ← 새 파드를 먼저 띄움
2             1                3 / 3      ← 준비되면 옛 파드 하나를 내림
(같은 일을 두 번 더)
0             3                3 / 3
```

새 파드가 준비 중인 동안에는 옛 파드 3개가 요청을 받아요. 새 파드가 준비된 다음에야 옛 파드를 내리니까 요청을 받는 파드는 늘 3개예요. 잠깐 4개까지 떠 있을 뿐이에요.[^surge] 1절의 나이 40초, 25초, 9초는 이 교대를 세 번 한 흔적이에요. 새 파드가 준비됐는지는 파드에 적어 둔 확인 방법(프로브, [23편](23-probes.md))으로 알아요.[^ready]

옛 묶음 `web-7c9d`는 파드가 0개가 돼도 지우지 않고 남겨 둬요. 새 틀에 문제가 있어서 앞 모습으로 돌아가고 싶을 때 쓰려고요. `kubectl rollout undo deployment web`을 치면 Deployment는 옛 틀을 다시 원하는 상태로 삼아요. 옛 틀의 지문은 `7c9d`이니 남아 있던 `web-7c9d`를 다시 키우고 `web-5f8b`를 줄여요. 이 되돌리기도 롤링 업데이트로 해요. 옛 묶음은 기본 설정에서 10개까지 남기고 그보다 오래된 것은 지워요.[^history]

??? info "심화: 교대 빠르기는 두 값이 정해요"
    파드가 아주 많아서 하나씩 바꾸기엔 오래 걸리거나 노드에 남는 자리가 없을 때 보는 칸이에요.

    `maxSurge`는 원하는 개수보다 더 띄워도 되는 파드 수이고 `maxUnavailable`은 원하는 개수보다 모자라도 되는 파드 수예요. 둘 다 기본값이 25%예요.[^surge] 퍼센트는 원하는 개수에 곱해서 개수로 바꿔요. 파드 3개의 25%는 0.75라서 `maxSurge`는 올려서 1개, `maxUnavailable`은 내려서 0개가 돼요. 그래서 5절에서 하나 더 띄우고 하나도 모자라지 않게 바꿨어요. 파드가 40개면 둘 다 10개라서 열 개씩 바꿔요.

    노드에 여유 자리가 없으면 `maxSurge: 0`, `maxUnavailable: 1`처럼 줄 수 있어요. 옛 파드 하나를 먼저 내리고 그 자리에 새 파드를 띄워요. 대신 바꾸는 동안 요청을 받는 파드가 하나 줄어요. 두 값을 함께 0으로 둘 수는 없어요.

## 정리

설정 한 줄을 바꿨는데 파드가 모두 새로 뜬 까닭은 그 줄이 파드 템플릿 안에 있어서예요. 파드는 이 틀로 찍어 내고 떠 있는 파드는 틀을 따라 고쳐지지 않아요. 틀 안의 줄이 하나라도 바뀌면 지문이 `7c9d`에서 `5f8b`로 바뀌고 새 지문의 ReplicaSet이 생겨요. 틀 밖의 `replicas`만 바꾸면 지문이 그대로라 같은 묶음이 개수만 맞춰요.

Deployment는 새 파드를 하나 띄우고 준비되면 옛 파드를 하나 내리기를 되풀이해요. 이 롤링 업데이트 덕분에 교대하는 동안에도 요청을 받는 파드가 3개 아래로 줄지 않아요. 옛 묶음은 남겨 둬서 되돌릴 때 다시 키워요.

새로 뜬 파드는 이름만 바뀌지 않고 주소도 바뀌어요. 다음 편의 질문이에요. 파드 IP가 계속 바뀌는데 어떻게 찾아갈까요?

### 새로 나온 말

- **파드 템플릿**(Pod template): 파드를 찍어 내는 틀. Deployment의 `template:` 아래에 이미지와 환경 변수가 적혀 있어요.
- **ReplicaSet**: 같은 지문의 파드를 정한 개수만큼 지키는 묶음. 지문마다 하나씩 생겨서 `web-7c9d`와 `web-5f8b`가 있었어요.
- **롤링 업데이트**(rolling update): 새 파드를 하나 띄우고 옛 파드를 하나 내리기를 되풀이하는 교대. 바꾸는 동안 요청을 받는 파드는 늘 3개였어요.

[^tpl]: Deployment의 `.spec.template`은 파드와 같은 모양의 문서예요. 실제 문서에서는 이미지와 환경 변수가 `spec.template.spec.containers` 아래에 있어요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#pod-template>
[^podupdate]: 떠 있는 파드에서 바꿀 수 있는 줄은 이미지 같은 몇 개뿐이에요. 틀을 바꾸면 그 틀을 쓰는 쪽이 새 파드를 만든다는 설명도 같은 문서에 있어요. <https://kubernetes.io/docs/concepts/workloads/pods/#pod-update-and-replacement>
[^hash]: 지문의 정식 이름은 `pod-template-hash` 라벨이에요. Deployment 컨트롤러가 틀을 해시해서 ReplicaSet과 그 파드에 붙여요. 파드 이름은 `Deployment 이름-지문-무작위 글자` 꼴이고 공식 문서 예에서 지문은 열 글자쯤이에요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#pod-template-hash-label>
[^trigger]: 공식 문서는 교대(rollout)가 틀(`.spec.template`)이 바뀔 때만 일어나고 개수를 바꾸는 일은 교대를 일으키지 않는다고 적어요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#updating-a-deployment>
[^surge]: 파드 3개짜리 예에서 "적어도 3개가 쓸 수 있는 상태이고 모두 합쳐 많아야 4개"라는 설명과 `maxSurge`·`maxUnavailable` 기본값 25%, 올림·내림 규칙이 Deployment 문서에 있어요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-update-deployment>
[^ready]: <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#container-probes>
[^history]: 남겨 두는 개수는 `revisionHistoryLimit`으로 정해요. 지운 묶음의 틀로는 돌아갈 수 없어요. <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#clean-up-policy>
