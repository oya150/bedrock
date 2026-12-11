# gVisor와 RuntimeClass: 컨테이너와 VM 사이에서 파드마다 고르기

사용자가 올린 문서 파일을 받아 미리보기 그림을 만드는 파드 `preview`가 있어요. 낯선 파일을 열다 보니 커널(운영체제의 중심으로 하드웨어를 직접 다루는 부분)의 버그를 노리는 입력이 들어올 수 있어요. 보통 컨테이너는 노드의 커널 하나를 같이 써서 그 버그에 그대로 노출돼요([4편](04-shared-kernel.md)). microVM에 넣으면 파드마다 자기 커널이 생겨요. 대신 커널 하나만큼 메모리를 더 쓰고 커널을 켜는 시간도 들어요([5편](05-microvm.md)).

이 편의 질문은 하나예요. **VM과 컨테이너 사이에는 무엇이 있을까요?** 답을 미리 말하면 그 사이에는 프로그램의 부탁을 중간에서 대신 받아 주는 방식(gVisor)이 있어요. 커널을 하나 더 켜지 않는 방식이에요. 세 방식은 떼어 놓는 정도와 속도와 돌릴 수 있는 프로그램의 범위를 서로 맞바꿔요. 쿠버네티스에서는 RuntimeClass라는 이름으로 파드마다 골라요.

!!! abstract "이 글에서 알게 되는 것"
    1. gVisor는 프로그램이 커널에 하는 부탁(시스템 호출)을 노드 커널 대신 받아 처리해요. 노드 커널에는 정해 둔 몇 가지만 부탁해요.
    2. gVisor는 보통 프로세스 자리에서 커널 일을 해서 뚫려도 침입자가 얻는 권한이 좁아요. 대신 부탁마다 한 번 더 거쳐 느려지고 그대로 돌지 않는 프로그램도 있어요.
    3. 노드에서 컨테이너를 띄우는 방식마다 쿠버네티스 이름(RuntimeClass)을 붙여 둬요. 파드에는 `runtimeClassName` 한 줄을 적어 그 이름을 골라요.

## 1. gVisor는 시스템 호출을 커널 앞에서 대신 받아요

프로그램은 파일을 열 때도 메모리를 더 받을 때도 커널에 부탁해요. 이 정해진 입구를 시스템 호출이라고 해요([운영체제 2편](../os/02-kernel-syscall.md)). 보통 컨테이너에서는 `preview`의 시스템 호출이 노드 커널로 곧장 가요. 그래서 꾸민 시스템 호출이 노드 커널의 버그를 바로 건드릴 수 있어요.

gVisor는 그 사이에 프로그램 하나를 세워요. 민원인 대신 서류를 받아 처리해 주는 대리인처럼 `preview`의 시스템 호출을 gVisor가 모두 먼저 받아요. 그리고 노드 커널에 넘기지 않고 gVisor가 직접 처리해요. 파일을 열어 달라면 gVisor가 관리하는 파일 목록에서 열어 줘요. 메모리를 달라면 gVisor가 나눠 줘요. 커널이 하던 일을 gVisor가 대신하는 거예요.[^gvisor] 아래 그림에서 왼쪽과 오른쪽의 빨간 화살표가 어디에 닿는지 보세요.

![왼쪽 보통 컨테이너: preview에서 빨간 굵은 화살표 시스템 호출이 곧장 아래 빨간 노드 커널로 간다. 오른쪽 gVisor: preview에서 빨간 굵은 화살표가 가운데 빨간 gVisor 상자로 가고 gVisor에서 노드 커널로는 가는 회색 화살표 하나만 내려가며 옆에 정해 둔 몇 가지. 노드 커널은 보통 색.](img/06/k8s06-proxy.svg)
**그림 1.** 보통 컨테이너의 부탁은 노드 커널에 곧장 닿고 gVisor에서는 gVisor에 닿아요.
{ .fig-cap }

gVisor도 일을 하려면 노드 커널이 있어야 해요. 다만 gVisor가 노드 커널에 하는 부탁은 몇 가지로 정해져 있고 프로그램이 보낸 부탁을 그대로 넘기는 일은 없어요.[^gvisor-sec] `preview`가 아무리 이상한 부탁을 꾸며도 그 부탁은 gVisor에 닿을 뿐 노드 커널에는 닿지 않아요.

gVisor 위에서 커널이 남긴 기록을 보는 `dmesg`를 치면 이것이 눈에 보여요. 보통 컨테이너라면 노드 커널의 기록이 나오거나 권한이 없다고 거절당해요. gVisor 위에서는 gVisor가 켜지며 남긴 기록이 나와요.[^dmesg]

```
$ kubectl exec preview -- dmesg
[    0.000000] Starting gVisor...
...
[    2.613217] Ready!
```

## 2. gVisor는 사용자 모드에서 커널 일을 해요

그럼 gVisor가 뚫리면 어떻게 될까요? 답은 gVisor가 어디서 도는지에 달려 있어요. CPU는 두 모드로 돌아요. 커널이 도는 커널 모드에서는 하드웨어를 다루는 명령까지 허락하고 보통 프로세스가 도는 사용자 모드에서는 그런 명령을 막아요([운영체제 2편](../os/02-kernel-syscall.md)).

gVisor는 커널 일을 하지만 도는 자리는 사용자 모드예요. 노드에서 보면 gVisor는 보통 프로세스 하나예요. 이렇게 사용자 모드에서 돌면서 커널 일을 해 주는 프로그램을 **사용자 공간 커널**이라고 해요.[^gvisor] 아래 그림에서 금이 간 gVisor에서 나가는 두 화살표를 보세요.

![위 칸 사용자 모드에 preview, 빨간 금이 간 gVisor, 다른 파드. 아래 칸 커널 모드에 노드 커널. gVisor에서 노드 커널로 가는 빨간 화살표와 옆 다른 파드로 가는 빨간 화살표 끝에 빨간 가위표.](img/06/k8s06-user.svg)
**그림 2.** gVisor가 뚫려도 침입자는 사용자 모드의 프로세스 하나를 얻을 뿐이라 노드 커널과 다른 파드로 가는 길은 막혀 있어요.
{ .fig-cap }

침입자가 gVisor의 버그로 gVisor를 손에 넣어도 얻는 것은 사용자 모드의 프로세스 하나예요. 그 프로세스가 노드 커널에 할 수 있는 부탁도 정해 둔 몇 가지뿐이에요. 새 파일을 열거나 네트워크 연결을 새로 만드는 부탁도 막혀 있어요.[^gvisor-sec] 노드 커널의 버그를 노리려면 벽을 한 겹 더 넘어야 해요. gVisor는 메모리를 잘못 다루는 실수가 적은 Go 언어로 써서 gVisor 자신에 버그가 숨을 틈도 줄였어요.[^gvisor]

microVM은 CPU의 가상화 기능으로 벽을 세웠어요. gVisor는 커널 일을 보통 프로세스가 맡는 방식으로 벽을 세워요. gVisor 문서는 이것을 VM과 규칙으로 거르는 방법(4편의 seccomp 같은 것)에 이은 세 번째 방법이라고 불러요.[^gvisor]

## 3. 세 방식은 서로 다른 것을 내줘요

대리인을 세운 대가는 둘이에요. 하나는 시간이에요. 보통 컨테이너에서는 부탁이 노드 커널로 한 번에 가는데 gVisor에서는 gVisor를 한 번 더 거쳐요. 그만큼 시스템 호출 하나에 드는 시간이 길어져요.[^gvisor] 파일과 네트워크를 쉴 새 없이 쓰는 프로그램일수록 이 차이가 쌓여요.

다른 하나는 돌릴 수 있는 프로그램의 범위예요. gVisor는 리눅스 커널이 받는 시스템 호출을 하나하나 다시 만들어 흉내 내요. 그런데 아직 흉내 내지 못한 호출이 있어요.[^gvisor] 그래서 드물게 쓰는 호출을 부르는 프로그램은 gVisor 위에서 그대로 돌지 않을 수 있어요. 쿠버네티스 문서도 gVisor 같은 샌드박스가 노드 자원을 더 쓰고 GPU 같은 장치와 맞지 않을 수 있다고 적어요. 샌드박스는 프로그램을 따로 떼어 가둬 두는 환경이에요.[^lksc]

세 방식을 한 표에 모으면 이래요.

| | 보통 컨테이너 | gVisor | microVM |
|---|---|---|---|
| 꾸민 시스템 호출이 닿는 곳 | 노드 커널 | gVisor | 그 VM의 커널 |
| 시스템 호출 하나에 드는 시간 | 짧음 | 길어짐 | 짧음 |
| 그대로 도는 프로그램 | 거의 다 | 일부는 안 됨 | 거의 다 (특별한 장치 빼고) |
| 파드마다 더 드는 메모리 | 거의 없음 | 조금 | 커널 하나만큼 |

모든 줄에서 앞서는 방식은 없어요. 그래서 파드마다 알맞은 방식이 달라요. `preview`에는 벽이 더 필요하고 내가 만든 데이터베이스 파드는 지금처럼 빠른 보통 컨테이너가 나아요. 남은 일은 쿠버네티스에 "이 파드는 이 방식으로"라고 알리는 거예요.

## 4. RuntimeClass로 파드마다 띄우는 방식을 골라요

노드에는 컨테이너를 실제로 띄우는 프로그램이 있어요. 이 프로그램을 **컨테이너 런타임**이라고 해요. containerd 같은 컨테이너 런타임은 띄우는 방식을 여럿 갖춰 둘 수 있어요. 보통 컨테이너를 띄우는 runc, gVisor로 띄우는 runsc, Kata Containers의 microVM으로 띄우는 kata 같은 것이에요.[^runsc] 이 방식 하나하나를 핸들러(handler)라고 불러요.

쿠버네티스에는 이 핸들러에 이름을 붙여 두는 문서가 있어요. 이 문서를 **RuntimeClass**라고 해요.[^rc]

```yaml
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor      # 쿠버네티스 안에서 부를 이름
handler: runsc      # 노드 컨테이너 런타임에 갖춰 둔 방식 이름
```

`kata`도 같은 꼴로 만들어 두면 클러스터에서 고를 수 있는 이름이 둘이 돼요.

```
$ kubectl get runtimeclass
NAME     HANDLER   AGE
gvisor   runsc     12d
kata     kata      12d
```

파드 쪽에서는 매니페스트(원하는 상태를 적은 문서)에 한 줄을 더해요.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: preview
spec:
  runtimeClassName: gvisor   # 이 한 줄로 방식을 골라요
  containers:
  - name: preview
    image: python:3.12
```

파드가 노드에 놓이면 그 노드의 kubelet이 파드를 받아요. kubelet은 노드마다 돌면서 파드를 띄우고 돌보는 쿠버네티스 프로그램이에요. kubelet은 `gvisor`라는 RuntimeClass를 찾아 핸들러가 `runsc`인 것을 보고 컨테이너 런타임에 runsc로 띄워 달라고 해요. 아래 그림에서 `preview`의 한 줄이 노드의 어느 칸으로 가는지 따라가 보세요.

![왼쪽 위 빨간 파드 preview 문서에 runtimeClassName: gvisor. 왼쪽 아래 RuntimeClass 문서 둘: gvisor → runsc, kata → kata. 오른쪽 노드 A 상자 안 kubelet과 컨테이너 런타임 아래 핸들러 세 칸 runc, 빨간 runsc, kata. preview에서 빨간 화살표가 gvisor RuntimeClass로, 거기서 빨간 화살표가 runsc 칸으로 간다.](img/06/k8s06-rc.svg)
**그림 3.** `preview`가 `gvisor`를 고르면 노드 A의 컨테이너 런타임이 runsc로 그 파드를 띄워요.
{ .fig-cap }

`runtimeClassName`이 없는 파드는 컨테이너 런타임의 기본 방식(보통 runc)으로 떠요. 그래서 벽이 더 필요한 파드에만 한 줄을 적으면 돼요.

## 5. 깔린 노드로만 보내고 더 드는 몫을 적어 둬요

적은 이름의 RuntimeClass가 없거나 노드가 그 핸들러로 띄우지 못하면 파드는 `Failed` 상태로 끝나요.[^rc] gVisor를 모든 노드에 깔지 않았다면 이 일이 생기기 쉬워요. 그래서 RuntimeClass에 두 칸을 더 적을 수 있어요.

```yaml
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor
handler: runsc
scheduling:
  nodeSelector:
    sandbox: gvisor     # 이 라벨이 붙은 노드로만
overhead:
  podFixed:
    memory: 64Mi        # 파드마다 더 드는 몫 (예로 든 값)
    cpu: 100m
```

`scheduling.nodeSelector`에는 gVisor를 깐 노드에 붙여 둔 라벨(노드에 붙인 이름표)을 적어요. 이 RuntimeClass를 고른 파드는 그 라벨이 붙은 노드로만 가요. `overhead`에는 gVisor나 microVM이 파드마다 더 쓰는 CPU와 메모리를 적어요. 쿠버네티스는 파드를 놓을 노드를 고를 때 이 몫을 더해서 따져요.[^rc]

어느 방식을 고를지는 돌려 봐야 알 때가 많아요. `preview`를 gVisor 위에서 띄워 보고 그대로 잘 돌고 느려진 정도를 참을 만하면 gVisor를 써요. microVM보다 메모리를 덜 쓰니까요. 드문 시스템 호출 때문에 안 돌거나 파일과 네트워크를 많이 써서 너무 느려지면 `kata`로 바꿔요. 어느 쪽이든 파드에서 고치는 것은 `runtimeClassName` 한 줄이에요.

## 정리

컨테이너와 VM 사이에는 gVisor가 있어요. gVisor는 프로그램의 시스템 호출을 노드 커널 앞에서 대신 받아 처리하고 노드 커널에는 정해 둔 몇 가지만 부탁해요. gVisor 자신은 사용자 모드에서 커널 일을 하는 사용자 공간 커널이라서 뚫려도 침입자는 보통 프로세스 하나를 얻을 뿐이에요. 커널을 하나 더 켜지 않으니 microVM보다 메모리를 덜 쓰지만 부탁마다 한 번 더 거쳐서 느려지고 그대로 돌지 않는 프로그램도 있어요.

보통 컨테이너, gVisor, microVM은 떼어 놓는 정도와 속도와 돌릴 수 있는 프로그램의 범위를 서로 맞바꿔요. 쿠버네티스에서는 RuntimeClass가 노드 컨테이너 런타임의 방식(runsc, kata)에 이름을 붙이고 파드는 `runtimeClassName` 한 줄로 그 이름을 골라요.

여기까지는 파드 하나가 어떻게 뜨는지를 봤어요. 다음 편의 물음은 이거예요. 쿠버네티스는 명령을 어떻게 따를까요?

### 새로 나온 말

- **사용자 공간 커널**: 사용자 모드의 보통 프로세스로 돌면서 커널 일을 해 주는 프로그램. gVisor가 `preview`의 시스템 호출을 이렇게 받아 처리했어요.
- **컨테이너 런타임**: 노드에서 컨테이너를 실제로 띄우는 프로그램. containerd가 runc, runsc, kata 같은 방식을 갖춰 둬요.
- **RuntimeClass**: 컨테이너 런타임의 방식 하나에 붙인 쿠버네티스 이름. `name: gvisor`, `handler: runsc`로 만들고 파드에 `runtimeClassName: gvisor`를 적어 골라요.

[^gvisor]: gVisor 문서 소개. 사용자 공간에서 도는 응용 프로그램 커널이고 메모리 안전한 Go로 썼다고 적어요. 그 대가로 응용 프로그램 호환성이 줄고 시스템 호출마다 드는 비용이 늘어요. VM과 규칙 기반 방법에 이은 세 번째 접근이라고 불러요. <https://gvisor.dev/docs/>
[^gvisor-sec]: gVisor 보안 모델 문서. 어떤 시스템 호출도 노드 커널로 그대로 넘기지 않아요. 커널 일을 하는 부분(Sentry)은 노드 커널에 정해진 적은 수의 호출만 하고 새 파일과 소켓을 만들지 못한다고 적어요. <https://gvisor.dev/docs/architecture_guide/security/>
[^dmesg]: gVisor의 Docker 시작 안내는 runsc로 띄운 컨테이너에서 `dmesg`를 치면 `Starting gVisor...`로 시작해 `Ready!`로 끝나는 기록이 나오는 예를 보여 줘요. <https://gvisor.dev/docs/user_guide/quick_start/docker/>
[^lksc]: 쿠버네티스 문서 "Linux kernel security constraints for Pods and containers". 더 격리된 환경이 필요하면 gVisor 같은 샌드박스를 고려하라고 해요. 다만 노드 자원을 더 쓰고 GPU 등과 호환 문제가 있을 수 있다고 적어요. <https://kubernetes.io/docs/concepts/security/linux-kernel-security-constraints/>
[^runsc]: runsc는 gVisor를 띄우는 OCI 규격 컨테이너 런타임이에요. gVisor의 containerd 안내는 `handler: runsc`인 RuntimeClass `gvisor`와 `runtimeClassName: gvisor`를 적은 파드 예를 보여 줘요. <https://gvisor.dev/docs/user_guide/containerd/quick_start/> 핸들러 이름은 노드의 컨테이너 런타임 설정에서 정해서 설치한 곳마다 다를 수 있어요.
[^rc]: 쿠버네티스 RuntimeClass 문서(쿠버네티스 1.20부터 안정). 없는 RuntimeClass를 적거나 핸들러로 띄우지 못하면 파드가 `Failed`로 끝나요. `scheduling`의 `nodeSelector`는 파드의 것과 합쳐지고 `overhead`는 파드를 놓을 노드를 고를 때 더해져요. <https://kubernetes.io/docs/concepts/containers/runtime-class/>
