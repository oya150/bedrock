# 이미지와 레이어: 층층이 쌓인 컨테이너의 틀

같은 바탕으로 만든 이미지 둘을 차례로 받으면 두 번째 이미지는 화면에 "Already exists"가 줄줄이 뜨고 한 줄만 새로 받아요. 처음 받는 이미지인데 이미 있다는 게 무엇일까요? 또 컨테이너 안에서 고친 파일은 컨테이너를 지우고 다시 띄우면 사라져요.

이 편의 질문은 하나예요. **이미지는 왜 층층이 쌓여 있을까요?** 답을 미리 말하면 같은 층을 한 번만 받고 한 번만 저장하려는 거예요. 층은 읽기만 하고 컨테이너가 고친 것은 맨 위 층에만 써요.

!!! abstract "이 글에서 알게 되는 것"
    1. 컨테이너를 만드는 틀(이미지)은 아래 층에서 바뀐 파일만 담은 층(레이어) 여러 장으로 되어 있어요. 커널이 층을 겹쳐 파일 나무 하나로 보여 줘요.
    2. 층마다 내용으로 계산한 지문이 붙어 있어요. 지문이 같은 층은 한 번만 받고 디스크에도 한 벌만 둬요.
    3. 이미지 층은 읽기만 해요. 컨테이너가 파일을 고치면 그 파일을 맨 위 쓰기 층에 복사해서 고쳐요. 쓰기 층은 컨테이너를 지우면 함께 사라져요.

## 1. 이미지는 컨테이너 안에 보일 파일과 실행 명령이에요

컨테이너는 커널을 같이 쓰는 보통 프로세스에 칸막이와 사용량 한도를 씌운 것이에요([1편](01-container.md)). 칸막이 안에는 파일 나무가 따로 보여요. 이 편은 그 파일이 어디서 오는지 이야기해요.

예시는 파이썬으로 짠 웹 서버 `api`예요. 이미지는 보통 Dockerfile이라는 설명서로 만들어요. `#`으로 시작하는 줄은 설명이에요.

```dockerfile
# 바탕: 기본 도구와 파이썬
FROM python:3.12-slim
# 라이브러리 설치
RUN pip install flask
# 내 코드
COPY app.py /app/
# 켤 때 실행할 명령
CMD ["python", "/app/app.py"]
```

이렇게 컨테이너 안에 보일 파일 묶음과 켤 때 실행할 명령을 담은 것을 **이미지**(image)라고 해요.[^image] 컨테이너를 만드는 틀이에요. 같은 이미지로 컨테이너를 몇 개든 띄울 수 있어요.

이미지를 파일 한 덩어리로 묶으면 어떻게 될까요? 같은 바탕에 flask를 깔고 코드만 다른 이미지 `worker`가 하나 더 있다고 해 볼게요. 덩어리로 받으면 파이썬과 flask를 두 번 받고 디스크에도 두 번 둬요. `app.py` 한 줄을 고쳐도 덩어리 전체를 다시 받아요. 그래서 이미지는 층으로 나눠요.

## 2. 레이어는 아래 층에서 바뀐 파일만 담아요

Dockerfile에서 파일을 바꾸는 명령 하나가 층 하나가 돼요.[^build] `RUN pip install flask`는 flask 파일만 담은 층을, `COPY app.py`는 `app.py` 하나만 담은 층을 만들어요. `CMD`는 파일을 바꾸지 않으니 층을 만들지 않아요. `FROM`으로 가져온 바탕은 그 자체로 층 여럿이지만 이 편에서는 한 층으로 칠게요.

투명 필름 여러 장을 겹친 걸 떠올려 보세요. 필름마다 아래 필름에서 바뀐 것만 그려 두고 겹쳐서 위에서 내려다보면 그림 한 장이 보여요. 이 필름 한 장에 해당하는 것을 **레이어**(layer)라고 해요.[^layer] 레이어를 겹쳐 파일 나무 하나로 보여 주는 일은 커널이 해요. 리눅스에서는 이 일에 OverlayFS라는 겹쳐 쓰는 파일시스템을 많이 써요.[^overlay]

아래 그림에서 왼쪽 세 층과 오른쪽의 보이는 파일을 비교해 보세요.

![왼쪽에 아래부터 쌓인 둥근 네모 세 층. 바탕 층에 /bin/sh와 /etc/app.conf, flask 층에 flask, 코드 층에 /app/app.py. 오른쪽 빨간 상자 컨테이너 안에서 보이는 것에 /bin/sh, /etc/app.conf, flask, /app/app.py 넷. 빨간 화살표가 층에서 상자로 간다.](img/02/k8s02-layers.svg)
**그림 1.** 층마다 바뀐 파일만 있는데 겹쳐 보면 파일 넷이 한 나무로 보여요.
{ .fig-cap }

겹쳐 보는 규칙은 하나예요. 같은 경로의 파일이 여러 층에 있으면 위 층 것이 보여요. 파이썬으로 흉내 내면 이래요.

```python
layers = [                                  # 아래 층부터
    {"/bin/sh": "sh", "/etc/app.conf": "debug=false"},   # 바탕 층
    {"/usr/lib/flask": "flask"},                         # flask 층
    {"/app/app.py": "print('hi')"},                      # 코드 층
]

def view(layers):                           # 위 층이 아래 층을 가려요
    merged = {}
    for layer in layers:
        merged.update(layer)
    return merged

print(sorted(view(layers)))
# ['/app/app.py', '/bin/sh', '/etc/app.conf', '/usr/lib/flask']
```

위 층에서 아래 층의 파일을 지우면 어떻게 될까요? 아래 층은 고칠 수 없어서 위 층에 "이 파일은 없는 것으로 봐요"라는 표시만 남겨요.[^wh] 아래 층의 파일은 그대로 있어서 위 층에서 큰 파일을 지워도 이미지는 작아지지 않아요.

## 3. 지문이 같은 층은 한 번만 받고 한 벌만 둬요

층마다 지문이 붙어요. 층 내용을 해시 함수에 넣어 얻은 값이에요. 해시 함수는 값을 넣으면 정해진 길이의 값을 내주는 계산이에요. 같은 내용엔 늘 같은 값이 나오고 조금만 달라도 전혀 다른 값이 나와요. 이미지에서는 SHA-256을 쓰고 이 지문을 다이제스트(digest)라고 불러요.[^digest]

```python
import hashlib

def digest(content):                        # 층 내용 → 지문
    return "sha256:" + hashlib.sha256(content).hexdigest()

print(digest(b"app.py v1")[:19])            # sha256:35744695cd8e
print(digest(b"app.py v1")[:19])            # sha256:35744695cd8e  같은 내용
print(digest(b"app.py v2")[:19])            # sha256:7020cc37f7ce  한 글자 다름
```

실제 다이제스트는 `sha256:` 뒤에 64글자가 붙는데 여기서는 앞 12글자만 찍었어요. 이미지를 받을 때 컴퓨터는 층 목록부터 받아요. 목록에는 층마다 지문이 적혀 있어요. 컴퓨터는 이 지문을 자기가 가진 층의 지문과 맞춰 보고 없는 층만 받아요. `api`를 받은 다음 `worker`를 받으면 이렇게 나와요.

```
$ docker pull example/worker:1.0
1.0: Pulling from example/worker
a3f1c2d9e8b7: Already exists
7c2e5f0a1b3d: Already exists
4b8d9e6c2f10: Pull complete
```

바탕 층 `a3f1…`와 flask 층 `7c2e…`는 `api`의 층과 지문이 같아서 받지 않았어요. 지문이 같으면 내용도 같으니까요. 코드 층 `4b8d…`만 받았어요. 아래 그림은 받은 뒤의 디스크예요.

![가운데 이 컴퓨터의 디스크 상자 안에 층 넷 a3f 바탕, 7c2 flask, e91 api 코드, 빨간 4b8 worker 코드. 왼쪽 api 이미지에서 선 셋이 a3f, 7c2, e91로 간다. 오른쪽 worker 이미지에서 선 셋이 a3f, 7c2, 빨간 4b8로 간다. 아래에 이미지 둘, 층 넷.](img/02/k8s02-share.svg)
**그림 2.** 이미지 둘이 바탕 층과 flask 층을 같이 써서 디스크에는 층 넷만 있어요.
{ .fig-cap }

덩어리로 받았다면 바탕과 flask가 두 벌씩 있었을 거예요.[^share] `app.py`를 고쳐 새 `api` 이미지를 만들 때도 같아요. 바뀐 것은 코드 층뿐이라 그 층 하나만 새로 받아요.

그래서 Dockerfile에서는 층 순서가 중요해요. 한 층이 바뀌면 그 위의 층은 모두 다시 만들어져요.[^cache] `COPY app.py`를 `RUN pip install flask`보다 먼저 두면 코드를 고칠 때마다 flask 층까지 새로 만들어지고 다시 받아야 해요. 자주 바뀌는 코드는 맨 위 층에 둬요.

## 4. 컨테이너가 고친 파일은 맨 위 쓰기 층에 들어가요

같은 `api` 이미지로 컨테이너 둘 `api-1`과 `api-2`를 띄웠어요. 둘은 디스크에 한 벌 있는 같은 층을 같이 봐요. 그래서 이미지 층은 읽기만 해요. 한 컨테이너가 이미지 층을 고치면 다른 컨테이너의 파일까지 바뀌니까요.

그 대신 컨테이너마다 맨 위에 빈 층을 하나씩 얹어요. 이 층을 쓰기 층이라고 해요. `api-1`이 `/etc/app.conf`를 고치면 커널은 이 파일을 바탕 층에서 `api-1`의 쓰기 층으로 복사하고 그 복사본을 고쳐요. 아래 그림에서 빨간 곡선 화살표를 따라가 보세요.

![아래에 바탕 층, flask 층, 코드 층 세 둥근 네모가 쌓여 있고 오른쪽에 이미지 층: 읽기만. 위에 api-1 쓰기 층과 api-2 쓰기 층 두 네모. 바탕 층의 /etc/app.conf에서 빨간 곡선 화살표가 api-1 쓰기 층의 빨간 app.conf* 칸으로 올라간다. api-1 위에 빨간 글씨 debug=true, api-2 위에 회색 글씨 debug=false. api-2 쓰기 층은 비어 있다.](img/02/k8s02-cow.svg)
**그림 3.** `api-1`이 고친 `app.conf`는 `api-1`의 쓰기 층에만 있고 `api-2`는 원래 파일을 봐요.
{ .fig-cap }

이렇게 파일을 처음 고칠 때 맨 위 층으로 복사해서 고치는 방법을 **쓸 때 복사**(copy-on-write)라고 해요.[^driver] 앞의 흉내 코드에 쓰기 층을 하나 얹으면 이래요.

```python
upper = {}                                  # api-1의 쓰기 층
upper["/etc/app.conf"] = "debug=true"       # 고친 파일은 여기에만

print(view(layers + [upper])["/etc/app.conf"])   # api-1: debug=true
print(view(layers)["/etc/app.conf"])             # api-2: debug=false
```

`api-1`이 내려다보면 쓰기 층의 고친 파일이 아래 층의 원래 파일을 가려요. `api-2`의 쓰기 층은 비어 있어서 원래 파일이 보여요. 고치지 않은 파일은 복사하지 않으니 컨테이너를 열 개 띄워도 이미지 층은 디스크에 한 벌이에요.

복사는 파일 단위로 해요. OverlayFS에서는 큰 파일의 한 글자만 고쳐도 처음 한 번은 파일 전체를 쓰기 층으로 복사해요.[^copyup] 그만큼 첫 쓰기가 느리고 디스크도 더 써요.

## 5. 컨테이너를 지우면 쓰기 층도 사라져요

쓰기 층은 그 컨테이너의 것이라 컨테이너를 지우면 함께 지워져요.[^driver] 그래서 같은 이미지로 새로 띄우면 `app.conf`는 다시 `debug=false`예요.

고친 설정이라면 괜찮아요. 데이터베이스 파일이 쓰기 층에 있다면 컨테이너를 지울 때 데이터를 잃어요. 그래서 남겨야 할 데이터는 쓰기 층에 두지 않고 컨테이너에 따로 붙인 디스크에 써요. 쿠버네티스에서 디스크를 붙이는 방법은 [11편](11-persistent-volume.md)에서 봐요.

## 정리

이미지가 층층이 쌓인 까닭은 같은 층을 한 번만 받고 한 벌만 두려는 데 있어요. 이미지는 컨테이너 안에 보일 파일을 담은 틀이고 그 파일을 아래 층에서 바뀐 것만 담은 레이어로 나눠 둬요. 층마다 내용으로 계산한 지문이 붙어 있어서 `worker`를 받을 때 컴퓨터는 바탕 층과 flask 층을 이미 가졌다는 걸 알아봤어요. 자주 바뀌는 코드를 맨 위 층에 두면 고칠 때마다 그 층 하나만 다시 받아요.

이미지 층은 여러 컨테이너가 같이 보니 읽기만 해요. 컨테이너가 파일을 고치면 쓸 때 복사로 그 파일을 자기 쓰기 층에 복사해서 고쳐요. 쓰기 층은 컨테이너를 지우면 사라지니 남길 데이터는 따로 붙인 디스크에 써요.

컨테이너 안의 파일에는 주인이 있고 프로그램은 사용자로 돌아요. 다음 편에서는 이 물음을 다뤄요. 컨테이너 안의 root는 진짜 root일까요?

### 새로 나온 말

- **이미지**(image): 컨테이너 안에 보일 파일 묶음과 켤 때 실행할 명령을 담은 틀. `api` 이미지는 바탕, flask, 코드 세 층이에요.
- **레이어**(layer): 아래 층에서 바뀐 파일만 담은 층 하나. flask 층에는 flask 파일만 있어요.
- **쓸 때 복사**(copy-on-write): 파일을 처음 고칠 때 그 파일을 맨 위 층으로 복사해서 고치는 방법. `api-1`이 고친 `app.conf`는 `api-1`의 쓰기 층에만 있어요.

[^image]: 쿠버네티스 문서는 컨테이너 이미지를 앱을 돌리는 데 필요한 코드, 실행 환경, 라이브러리, 기본 설정값을 담은 바로 실행할 수 있는 소프트웨어 꾸러미라고 설명해요. <https://kubernetes.io/docs/concepts/containers/>
[^build]: 도커 문서 "Storage drivers". Dockerfile에서 파일시스템을 바꾸는 명령마다 층이 하나 생기고 나머지 명령은 이미지 정보만 바꿔요. <https://docs.docker.com/engine/storage/drivers/>
[^layer]: OCI 이미지 규격의 레이어 문서. 레이어는 아래 층에 대해 바뀐 것을 담은 묶음이고 차례로 겹쳐서 완전한 파일시스템을 만들어요. <https://github.com/opencontainers/image-spec/blob/main/layer.md>
[^overlay]: 도커 문서 "OverlayFS storage driver". 이미지 층을 아래 층으로, 컨테이너 층을 위 층으로 겹쳐 하나로 보여 줘요. <https://docs.docker.com/engine/storage/drivers/overlayfs-driver/>
[^wh]: OCI 이미지 규격의 레이어 문서 "Whiteouts" 절. 지운 파일 이름 앞에 `.wh.`를 붙인 빈 파일로 이 표시를 적어요. <https://github.com/opencontainers/image-spec/blob/main/layer.md>
[^digest]: OCI 이미지 규격의 디스크립터 문서. 다이제스트는 내용을 해시로 계산한 값이고 내용을 가리키는 이름으로 써요. 받은 쪽은 다이제스트를 따로 계산해서 확인해요. <https://github.com/opencontainers/image-spec/blob/main/descriptor.md>
[^share]: 도커 문서는 같은 바탕 층을 쓰는 이미지끼리 그 층을 한 번만 저장하고 이미 가진 층은 다시 받지 않는다고 설명해요. <https://docs.docker.com/engine/storage/drivers/>
[^cache]: 도커 문서 "Docker build cache". 층 하나가 바뀌면 그 뒤에 오는 층도 모두 다시 만들어져요. <https://docs.docker.com/build/cache/>
[^driver]: 도커 문서 "Storage drivers". 이미지 층은 읽기만 해요. 컨테이너를 만들면 그 위에 쓰기 층을 하나 얹고 컨테이너를 지우면 쓰기 층도 지워져요. 쓸 때 복사도 이 문서에 있어요. <https://docs.docker.com/engine/storage/drivers/>
[^copyup]: 도커 문서 "OverlayFS storage driver". OverlayFS의 복사(copy_up)는 큰 파일이라도 파일 전체를 복사해요. <https://docs.docker.com/engine/storage/drivers/overlayfs-driver/>
