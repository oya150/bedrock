# ConfigMap: 설정을 이미지 밖에 두기

웹 서버 프로그램을 시험용 클러스터에서 먼저 돌려 보고 운영 클러스터에 올려요. 그런데 접속할 데이터베이스 주소가 이미지 안 설정 파일에 들어 있어서 두 곳에 올릴 이미지를 따로 만들었어요. 시험을 통과한 이미지와 운영에 올린 이미지가 서로 다른 이미지가 됐어요.

이 편의 질문은 하나예요. **곳마다 값이 다른 설정은 어디에 두고 바꿀 때는 어떻게 할까요?** 답을 미리 말하면 설정을 ConfigMap에 꺼내 두고 이미지는 하나만 써요. 설정을 바꿀 때는 그 자리에서 고치지 않고 새 이름으로 하나 더 만들어 파드를 교대시켜요.

!!! abstract "이 글에서 알게 되는 것"
    1. 설정을 이미지에 넣으면 값이 다를 때마다 이미지를 새로 만들어요. 설정을 담는 쿠버네티스 문서(ConfigMap)에 꺼내 두면 이미지 하나를 어디서나 써요.
    2. 파드는 ConfigMap을 환경 변수나 파일로 받아요. 그 자리에서 고치면 환경 변수는 그대로이고 파일은 파드마다 다른 때에 바뀌어요.
    3. 바꿀 때는 새 이름의 ConfigMap을 만들고 파드 틀에 적힌 이름을 바꿔요. 그러면 파드가 하나씩 교대하고 되돌리기도 돼요.

## 1. 설정을 이미지에 넣으면 곳마다 이미지가 따로 생겨요

예시는 Deployment `web`이에요. 웹 서버 프로그램은 뜰 때 두 가지를 읽어요. 데이터베이스 주소 `DB_HOST`와 한 쪽에 글을 몇 개 보여 줄지 같은 값을 적은 설정 파일 `app.conf`예요. 처음에는 이 둘을 프로그램과 함께 이미지에 넣었어요.

이미지는 컨테이너를 만드는 틀이고 파일을 층층이 쌓아 만들어요([2편](02-image-layers.md)). 설정 파일도 그 가운데 한 층이 돼요. 시험용 클러스터는 시험용 데이터베이스 `db-test`를 봐야 하고 운영 클러스터는 `db`를 봐야 해요. 그래서 맨 위 설정 층만 다른 이미지 `web:1.0-test`와 `web:1.0-prod`가 생겨요.

이렇게 하면 불편한 곳이 둘이에요. 값 하나만 바꿔도 이미지를 새로 만들어 올려야 해요. 더 큰 문제는 시험한 것과 운영에 올린 것이 다른 이미지라는 점이에요. 두 이미지를 만드는 사이에 무언가 달라졌다면 시험은 그걸 잡지 못해요. 그래서 이미지에는 프로그램만 두고 설정은 클러스터마다 밖에서 넣어 줘요.

## 2. ConfigMap에 꺼내 두면 이미지 하나를 어디서나 써요

꺼낸 설정을 담는 곳이 **ConfigMap**이에요. 쿠버네티스에 올려 두는 문서 하나에 이름과 값의 짝을 여러 개 적어요.[^cm]

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: web-config
data:
  DB_HOST: db
  app.conf: |
    page_size = 20
    timeout = 5s
```

`data:` 아래 줄 하나가 짝 하나예요. 짝의 이름을 키라고 불러요. `DB_HOST`처럼 짧은 값도 담고 `app.conf`처럼 여러 줄짜리 파일을 통째로 값에 담기도 해요. ConfigMap 하나에는 1MiB까지 담을 수 있어서 큰 자료를 두는 곳은 못 돼요. 비밀번호도 여기 두지 않고 Secret에 따로 둬요. Secret은 비밀 값을 담는 문서이고 저장할 때 잠그고 읽을 권한을 좁힐 수 있어요([17편](17-secret.md)).

이제 두 클러스터에 같은 이름 `web-config`로 ConfigMap을 하나씩 올려요. 이름은 같고 `DB_HOST` 값만 달라요. 아래 그림에서 빨간 두 줄을 보세요.

![가운데 위 이미지 web:1.0에서 화살표 둘이 왼쪽 시험용 클러스터와 오른쪽 운영 클러스터로 간다. 두 클러스터 안에 web-config 문서. 시험용은 빨간 줄 DB_HOST: db-test, 운영은 빨간 줄 DB_HOST: db. 그 아래 줄은 둘 다 app.conf.](img/24/k8s24-envs.svg)
**그림 1.** 같은 이미지 `web:1.0`이 시험용에서는 `db-test`를, 운영에서는 `db`를 봐요.
{ .fig-cap }

두 클러스터가 같은 Deployment 매니페스트(원하는 상태를 적은 문서)와 같은 이미지를 써요. 다른 것은 ConfigMap 하나뿐이에요. 시험을 통과한 `web:1.0`을 그대로 운영에 올리니 시험한 것과 운영에서 도는 것이 같은 이미지예요.

## 3. 파드는 ConfigMap을 환경 변수나 파일로 받아요

ConfigMap에 둔 값을 파드 안 프로그램이 받는 길은 둘이에요. 환경 변수로 받거나 파일로 받아요. 환경 변수는 프로그램이 뜰 때 밖에서 넘겨받는 이름과 값의 짝이에요. `web`의 파드 템플릿(파드를 찍어 내는 틀, [8편](08-rolling-update.md))에 이렇게 적어요.

```yaml
      containers:
      - name: web
        image: web:1.0
        env:
        - name: DB_HOST              # 이 이름의 환경 변수에
          valueFrom:
            configMapKeyRef:
              name: web-config
              key: DB_HOST           # 이 키의 값을 넣어요
        volumeMounts:
        - name: config
          mountPath: /etc/web        # 키 하나가 이 폴더의 파일 하나로
      volumes:
      - name: config
        configMap:
          name: web-config
```

파일로 받을 때는 ConfigMap을 컨테이너 안 폴더 하나에 붙여요. 키 이름이 파일 이름이 되고 값이 파일 내용이 돼요.[^use] 떠 있는 파드에 들어가 보면 이래요.

```text
$ kubectl exec web-5f8b-a3k9d -- printenv DB_HOST
db
$ kubectl exec web-5f8b-a3k9d -- cat /etc/web/app.conf
page_size = 20
timeout = 5s
```

어느 길로 받을지는 프로그램이 설정을 어떻게 읽느냐에 따라 정해요. 짧은 값을 환경 변수로 읽는 프로그램이면 환경 변수로, 긴 설정을 파일에서 읽는 프로그램이면 파일로 줘요. 둘을 섞어 써도 돼요.

## 4. 그 자리에서 고치면 파드마다 다른 때에 바뀌어요

이제 `app.conf`의 `page_size`를 20에서 50으로 바꿔 볼게요. `web-config`를 그 자리에서 고치면 어떻게 될까요?

환경 변수로 받은 값은 떠 있는 파드에 닿지 않아요. 프로그램이 뜰 때 한 번 받은 값이라서예요. 파일로 받은 값은 바뀌어요. 노드마다 떠서 파드를 돌보는 kubelet이 붙여 둔 ConfigMap이 바뀌었는지 때때로 확인하다가 파일을 새 값으로 바꿔요.[^update] 그런데 kubelet은 노드마다 따로 일해요. 아래 그림에서 파드 셋이 50으로 바뀌는 때를 보세요.

![시간 줄 위에 web-1, web-2, web-3 세 줄. 왼쪽 점선 세로줄 ConfigMap 고침. 줄마다 20 막대가 이어지다 서로 다른 자리에서 빨간 50 막대로 바뀐다. 셋이 섞인 가운데 구간에 빨간 점선 테두리와 빨간 글씨 20과 50이 섞임.](img/24/k8s24-update.svg)
**그림 2.** ConfigMap을 고친 다음 파드마다 파일이 바뀌는 때가 달라서 한동안 20과 50이 섞여요.
{ .fig-cap }

그동안 같은 쪽을 열어도 요청이 어느 파드로 가느냐에 따라 글이 20개 보이기도 하고 50개 보이기도 해요. 빈틈이 하나 더 있어요. 많은 프로그램이 설정 파일을 뜰 때 한 번만 읽어요. 그러면 파일이 50으로 바뀌어도 프로그램은 메모리에 읽어 둔 20을 계속 써요. 그 자리에서 고치면 어느 파드가 언제 새 값을 쓰는지 알기 어려워요.

되돌리기도 문제예요. 50에 문제가 있어서 전 값으로 돌아가고 싶어도 `web-config`의 옛 내용은 이미 덮어써서 어디에도 없어요.

## 5. 바꿀 때는 새 이름으로 만들고 파드를 교대시켜요

그래서 설정을 바꿀 때는 새 이름으로 하나 더 만들어요. 이름에 번호를 붙여 지금 것은 `web-config-1`, 새 것은 `web-config-2`로 둬요. 그다음 파드 템플릿에 적힌 이름을 `web-config-2`로 바꿔요. 아래 그림에서 바뀐 이름과 지문을 보세요.

![위에 흐린 web-config-1 page_size = 20과 빨간 줄 web-config-2 page_size = 50. 아래 파드 템플릿 상자 안 configMap: name: 흐린 web-config-1 → 빨간 web-config-2. 오른쪽 지문 흐린 5f8b → 빨간 a31e, 아래 롤링 업데이트.](img/24/k8s24-rename.svg)
**그림 3.** 틀에 적힌 ConfigMap 이름이 바뀌어서 틀의 지문이 `5f8b`에서 `a31e`로 바뀌고 롤링 업데이트가 시작돼요.
{ .fig-cap }

ConfigMap의 이름은 파드 템플릿 안의 글자예요. 그래서 이름을 바꾸면 틀을 해시해서 얻은 지문이 `5f8b`에서 `a31e`로 바뀌어요. 틀이 바뀌었으니 Deployment는 새 파드를 하나 띄우고 준비되면 옛 파드를 하나 내리기를 되풀이해요(롤링 업데이트, [8편](08-rolling-update.md)). 새 파드는 뜰 때부터 50을 읽어요. 새 파드가 준비됐는지는 컨테이너에게 괜찮은지 묻는 프로브로 확인하니([23편](23-probes.md)) 섞이는 때가 교대하는 동안으로 줄고 언제 끝나는지도 보여요.

되돌리기도 돼요. 아래 그림에서 두 방법으로 되돌렸을 때 파드가 읽는 값을 비교해 보세요.

![가운데 점선으로 나뉜 두 칸. 왼쪽 같은 이름 덮어쓰기: web-config page_size = 50 하나, rollout undo 화살표 아래 빨간 상자 page_size = 50과 빨간 ✗. 오른쪽 새 이름으로 만들기: 빨간 줄 web-config-1 page_size = 20과 web-config-2 page_size = 50, rollout undo 화살표 아래 빨간 상자 page_size = 20과 빨간 ✓.](img/24/k8s24-undo.svg)
**그림 4.** 새 이름으로 만들었으면 `undo` 한 번에 옛 틀이 `web-config-1`을 다시 읽어 20으로 돌아가요.
{ .fig-cap }

`kubectl rollout undo deployment web`을 치면 Deployment는 지문 `5f8b`인 옛 틀로 돌아가요. 옛 틀에는 `web-config-1`이라는 이름이 적혀 있고 그 ConfigMap은 그대로 남아 있어요. 그래서 다시 뜬 파드는 20을 읽어요. 같은 이름을 덮어썼다면 옛 틀로 돌아가도 그 틀이 읽는 `web-config`는 이미 50이에요. 옛 ConfigMap은 되돌릴 일이 없을 때까지 지우지 않고 둬요.

이렇게 쓰면 한 번 만든 ConfigMap은 고칠 일이 없어요. 그럴 때는 ConfigMap에 `immutable: true`를 적어 아예 못 고치게 잠가요. 누가 실수로 고치는 일을 막아 주고 kubelet도 바뀌었는지 살피지 않아도 돼요.[^immutable] 새 이름을 손으로 붙이기 번거로우면 kustomize 같은 도구를 써요. 내용으로 만든 해시를 이름 끝에 붙여서 내용이 바뀌면 이름도 저절로 바뀌어요.[^kustomize]

## 정리

설정이 이미지 안에 있으면 곳마다 이미지를 따로 만들어야 하고 시험한 이미지와 운영하는 이미지가 달라져요. 설정을 ConfigMap으로 꺼내면 이미지는 `web:1.0` 하나로 충분해요. 클러스터마다 같은 이름의 ConfigMap을 두고 값만 달리 적어요. 파드는 ConfigMap을 환경 변수나 파일로 받아요.

ConfigMap을 그 자리에서 고치면 환경 변수는 그대로이고 파일은 파드마다 다른 때에 바뀌어요. 옛 값도 남지 않아요. 그래서 바꿀 때는 `web-config-2`처럼 새 이름으로 만들고 파드 템플릿의 이름을 바꿔요. 지문이 `5f8b`에서 `a31e`로 바뀌어 파드가 하나씩 교대하고 옛 ConfigMap이 남아 있어서 되돌리기도 돼요.

지금까지 본 파드는 계속 떠서 요청을 기다렸어요. 다음 편의 질문이에요. 한 번 돌고 끝나는 일은 쿠버네티스에 어떻게 맡길까요?

### 새로 나온 말

- **ConfigMap**: 설정을 이름과 값의 짝으로 담아 두는 쿠버네티스 문서. `web-config`에 `DB_HOST`와 `app.conf`를 담아 클러스터마다 값만 달리 뒀어요.

[^cm]: ConfigMap은 비밀이 아닌 설정을 키와 값의 짝으로 담아요. 담을 수 있는 데이터는 1MiB를 넘지 못하고 비밀 값은 Secret에 두라고 적혀 있어요. <https://kubernetes.io/docs/concepts/configuration/configmap/>
[^use]: 키 하나를 환경 변수로 받는 `configMapKeyRef`, 모든 키를 한꺼번에 받는 `envFrom`, 폴더에 붙이는 볼륨 방식이 이 문서에 있어요. <https://kubernetes.io/docs/tasks/configure-pod-container/configure-pod-configmap/>
[^update]: 붙여 둔 ConfigMap이 바뀌면 kubelet이 주기적으로 확인하다가 파일을 새 값으로 바꿔요. 고친 순간부터 파일이 바뀌기까지 걸리는 시간은 kubelet 설정에 따라 달라요. 하위 경로(`subPath`)로 붙인 파일과 환경 변수는 바뀌지 않아요. <https://kubernetes.io/docs/concepts/configuration/configmap/#mounted-configmaps-are-updated-automatically>
[^immutable]: `immutable: true`인 ConfigMap은 고칠 수 없고 지우고 다시 만들어야 해요. 문서는 실수로 고치는 일을 막고 kubelet이 지켜보지 않아도 되어 API 서버의 부담이 준다고 적어요. <https://kubernetes.io/docs/concepts/configuration/configmap/#configmap-immutable>
[^kustomize]: kustomize의 `configMapGenerator`는 내용으로 만든 해시를 이름 끝에 붙여요. 내용이 바뀌면 이름이 바뀌어서 파드 템플릿도 바뀌어요. <https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/>
