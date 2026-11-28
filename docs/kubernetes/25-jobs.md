# Job과 CronJob: 끝나는 일 맡기기

빵집 앱에는 밤마다 한 번 도는 프로그램이 있어요. 어제 들어온 주문을 모아 하루 매출 정리표를 만드는 프로그램이에요. 이 프로그램을 주문 처리처럼 Deployment로 띄웠더니 아침에 정리표가 여러 장 쌓여 있어요. 이 글을 읽고 나면 할 일을 마치고 멈춰야 하는 프로그램을 쿠버네티스에 어떻게 맡기는지 알게 돼요. 밤마다 하는 정리나 한 번만 하는 자료 옮기기처럼 끝이 있는 일은 서버 곳곳에 있어요.

!!! abstract "이 글에서 알게 되는 것"
    1. Deployment는 파드가 끝나도 다시 띄워요. 끝나는 일은 성공하면 완료로 적고 멈추는 Job에 맡겨요.
    2. Job은 실패한 일을 정해 둔 횟수까지 새 파드로 다시 해 봐요. 큰 일은 여러 파드에 나눠 맡겨요.
    3. CronJob은 시간표에 맞춰 Job을 만들어요. 같은 일이 두 번 돌 수도 있어서 두 번 돌아도 결과가 같게 짜요.

## 1. Deployment에 맡기면 끝난 프로그램이 다시 시작해요

[9편](09-service.md) 끝에서 밤마다 혼자 돌며 지난 주문을 정리하는 작업을 잠깐 봤어요. 이 정리 프로그램은 주문 장부에서 어제 주문을 읽고 매출 정리표를 한 장 만든 다음 끝나요. 몇 분이면 할 일을 마치는 프로그램이에요.

처음에는 익숙한 방법으로 띄웠어요. 주문 처리처럼 Deployment 매니페스트에 `replicas: 1`로 적었어요([7편](07-reconcile-loop.md)). 아래 그림에서 파드가 한 일을 시간 순서대로 따라가 보세요.

![가로 시간 축 위에 정리 파드의 막대 셋이 이어진다. 막대마다 실행, 끝에 끝. 둘째와 셋째 막대 앞에 빨간 다시 시작. 아래 줄에 정리표 1, 정리표 2, 정리표 3이 있고 2와 3이 빨갛다.](img/25/k8s25-deploy.svg)
**그림 1.** 정리 프로그램은 일을 마치고 끝났는데 쿠버네티스가 다시 띄워서 같은 날 정리표가 세 장이 됐어요.
{ .fig-cap }

까닭은 Deployment가 지키는 원하는 상태에 있어요. Deployment가 지키는 상태는 "파드 1개가 늘 떠 있다"예요. 주문 처리처럼 손님을 계속 기다리는 프로그램에는 이게 맞아요. 그런 프로그램이 끝났다면 무언가 잘못된 거니까요. 그래서 Deployment로 띄운 파드는 끝나면 언제나 다시 시작하도록 정해져 있어요.[^restart] 다시 시작할 때마다 조금씩 더 오래 기다리긴 하지만 멈추지는 않아요.

정리 프로그램이 바라는 상태는 달라요. "한 번 성공하고 끝난다"예요. 이 상태를 지켜 주는 매니페스트 종류가 따로 있어요.

## 2. Job은 파드가 성공하면 완료로 적고 멈춰요

정리 프로그램을 이번에는 이렇게 적어요.

```yaml
kind: Job
metadata:
  name: daily-report
spec:
  template:              # 파드 템플릿
    spec:
      containers:
      - name: report
        image: report:1
      restartPolicy: Never
```

파드 템플릿은 [8편](08-rolling-update.md)에서 본 파드를 찍어 내는 틀이에요. 맨 아래 `restartPolicy: Never`는 컨테이너가 끝나도 그 자리에서 다시 시작하지 말라는 줄이에요. 이렇게 끝나는 일을 맡는 매니페스트 종류를 **Job**이라고 해요.[^job]

Job도 7편의 컨트롤러처럼 일해요. Job을 맡은 컨트롤러가 파드를 하나 만들어요. 파드 안 프로그램은 일을 마치면 끝나면서 숫자 하나를 남겨요. 0이면 성공이고 다른 숫자면 실패예요. 이 숫자를 종료 코드라고 해요. 종료 코드가 0이면 Job은 "성공 1개"를 적고 더는 파드를 만들지 않아요.

아래 그림에서 같은 프로그램이 끝난 다음 두 칸이 어떻게 갈리는지 보세요.

![두 칸이 나란히 있다. 왼쪽 Deployment 칸: 원하는 상태 늘 1개, 파드 끝 다음 화살표가 다시 시작으로 가고 다시 파드로 돌아온다. 오른쪽 빨간 Job 칸: 원하는 상태 성공 1번, 파드 끝 0 다음 빨간 화살표가 빨간 완료로 간다.](img/25/k8s25-job.svg)
**그림 2.** 같은 프로그램이 끝나도 Deployment는 다시 띄우고 Job은 완료로 적고 멈춰요.
{ .fig-cap }

두 컨트롤러 모두 원하는 상태와 지금 상태를 비교해서 맞춰요. 다른 곳은 세는 것 하나예요. Deployment는 떠 있는 파드를 세고 Job은 성공한 파드를 세요. 성공한 파드가 1개가 되면 원하는 상태에 닿았으니 할 일이 없어요.

끝난 파드는 바로 지우지 않고 남겨 둬요. 그래서 일이 끝난 다음에도 `kubectl logs`로 그 파드의 기록을 볼 수 있어요.

## 3. 실패하면 정해 둔 횟수까지 다시 해 봐요

어느 밤 정리 프로그램이 주문 장부에 닿지 못하고 실패로 끝났어요. 장부 파드가 마침 새로 뜨는 중이었어요. 이럴 때는 조금 있다 다시 하면 대개 돼요.

Job은 파드가 실패하면 새 파드를 만들어 다시 해 봐요. 몇 번까지 다시 해 볼지는 Job의 `spec`에 `backoffLimit`으로 적어요. `backoffLimit: 2`로 적으면 처음 한 번에 더해 두 번까지 다시 해 봐요. 아래 그림에서 두 줄의 맨 끝을 보세요.

![위아래 두 줄. 위 줄: 시도 1 ✗, 시도 2 ✓, 화살표 끝에 Job 완료. 아래 줄: 시도 1 ✗, 시도 2 ✗, 시도 3 ✗, 화살표 끝에 빨간 Job 실패. 왼쪽 위에 backoffLimit 2.](img/25/k8s25-retry.svg)
**그림 3.** 위 Job은 두 번째에 성공해서 완료됐고 아래 Job은 세 번 모두 실패해서 실패로 끝났어요.
{ .fig-cap }

다시 해 볼 때마다 Job은 조금씩 더 오래 기다렸다 새 파드를 만들어요.[^backoff] 잠깐 막힌 장부가 돌아올 시간을 버는 거예요. 정한 횟수를 다 쓰면 Job은 실패로 적고 멈춰요. 그다음은 사람이 기록을 보고 까닭을 찾을 차례예요.

끝을 정해 두는 데는 까닭이 있어요. 프로그램에 버그가 있으면 몇 번을 다시 해도 실패해요. 그런 프로그램이 밤새 장부를 두드리게 둘 수는 없어요.

## 4. 큰 일은 여러 파드에 나눠 맡겨요

정리표 양식이 바뀌어서 지난주 일주일 치 주문을 다시 정리해야 해요. 하루 치에 몇 분 걸리는 일이라 파드 하나가 일곱 날을 이어서 하면 일곱 배 걸려요.

Job에는 숫자 두 개를 더 적을 수 있어요. `completions`는 성공해야 할 파드 수이고 `parallelism`은 한꺼번에 띄울 파드 수예요. 파드 하나가 하루씩 맡게 `completions: 7`로 적어요. 장부가 너무 바빠지지 않게 `parallelism: 3`으로 적어요.

아래 그림에서 한 번에 뜬 파드가 몇 개인지 세어 보세요.

![가로로 시간이 흐르고 세로로 칸 세 줄. 첫 차례에 월, 화, 수, 둘째 차례에 목, 금, 토, 셋째 차례에 일이 들어 있다. 오른쪽에 빨간 성공 7/7.](img/25/k8s25-parallel.svg)
**그림 4.** 한 번에 파드 셋까지만 떠서 월요일부터 일요일까지 일곱 날을 나눠 정리했어요.
{ .fig-cap }

그림은 셋씩 차례로 그렸어요. 실제로는 하나가 끝나면 그 자리에 다음 파드가 들어가요. Job은 성공한 파드가 7개가 되면 완료로 적어요.

그럼 파드마다 어느 날을 맡을지는 어떻게 알까요? Job에 `completionMode: Indexed`를 적으면 Job이 파드마다 0부터 6까지 번호를 하나씩 줘요. 프로그램은 자기 번호를 읽고 0이면 월요일을, 6이면 일요일을 정리해요.[^indexed]

## 5. CronJob은 시간표에 맞춰 Job을 만들어요

이제 매일 밤 정리를 맡길 차례예요. 사람이 밤마다 Job 매니페스트를 보낼 수는 없어요. 시간표를 적어 두면 그 시각마다 Job을 만들어 주는 매니페스트 종류가 있어요. 이 종류를 **CronJob**이라고 해요.

```yaml
kind: CronJob
metadata:
  name: daily-report
spec:
  schedule: "0 2 * * *"
  jobTemplate:           # 시각마다 만들 Job의 틀
    spec:
      template:
        ...
```

`schedule`에 적은 다섯 칸은 차례로 분, 시, 날짜, 달, 요일이에요. 아래 그림에서 빨간 두 칸을 보세요.

![다섯 칸 0, 2, *, *, * 아래에 각각 분, 시, 날짜, 달, 요일. 0과 2가 빨갛다. 아래에 빨간 날마다 2시 0분.](img/25/k8s25-schedule.svg)
**그림 5.** 분 칸이 0이고 시 칸이 2이고 나머지가 `*`라서 날마다 새벽 2시 0분이에요.
{ .fig-cap }

`*`는 "아무 값이나"라는 뜻이에요. 이렇게 시간표를 적는 방법은 리눅스에서 오래 써 온 cron이라는 프로그램에서 왔어요. 시간대를 따로 적지 않으면 쿠버네티스의 컨트롤러가 도는 컴퓨터의 시간대를 따라요. `timeZone` 칸에 시간대를 적어 두면 헷갈리지 않아요.[^cron]

CronJob을 맡은 컨트롤러는 시간표의 시각이 올 때마다 `jobTemplate`으로 Job을 하나 만들어요. 아래 그림에서 날마다 생긴 Job을 따라가 보세요.

![왼쪽 CronJob daily-report 상자에서 가로줄이 오른쪽으로 뻗고 줄 위에 월 2시, 화 2시, 수 2시, 목 2시 점이 있다. 점마다 아래로 Job 상자가, 그 아래로 파드 상자가 붙어 있다. 목 2시와 그 Job, 파드가 빨갛다.](img/25/k8s25-cron.svg)
**그림 6.** CronJob이 날마다 2시에 Job을 하나씩 만들고 Job은 저마다 파드를 만들어요.
{ .fig-cap }

CronJob은 파드를 직접 만들지 않아요. 시각을 지키는 일은 CronJob이 맡고 끝날 때까지 다시 해 보는 일은 Job이 맡아요. 그래서 3절의 `backoffLimit`도 4절의 `completions`도 `jobTemplate` 안에 그대로 적으면 돼요.

## 6. 같은 일이 두 번 돌아도 결과가 같게 짜요

장부가 몹시 느린 날에는 정리가 길어져요. 다음 시각이 왔는데 앞 Job이 아직 돌고 있으면 어떻게 될까요? CronJob의 `concurrencyPolicy` 칸에 적은 대로 해요.[^concurrency] 아래 그림에서 빨간 세로선이 다음 시각이에요.

![세 줄. 줄마다 앞 Job 막대가 빨간 세로선 다음 시각을 넘어간다. Allow 줄: 새 Job 막대가 겹쳐서 함께 돈다. Forbid 줄: 새 Job 자리가 점선이고 ✗, 건너뜀. Replace 줄: 앞 Job 막대가 세로선에서 ✗로 끊기고 새 Job 막대가 시작한다.](img/25/k8s25-overlap.svg)
**그림 7.** 앞 Job이 안 끝났을 때 Allow는 둘 다 돌리고 Forbid는 새 Job을 건너뛰고 Replace는 앞 Job을 멈춰요.
{ .fig-cap }

아무것도 적지 않으면 Allow예요. 정리표처럼 둘이 같은 표를 동시에 고치면 곤란한 일에는 Forbid를 적어요.

Forbid를 적어도 같은 일이 두 번 도는 것을 모두 막지는 못해요. 파드가 일을 거의 마쳤을 때 노드가 꺼지면 Job은 새 파드로 처음부터 다시 해요. 드물게는 CronJob이 한 시각에 Job을 두 개 만들 수도 있어요. 그래서 공식 문서도 이런 일은 두 번 돌아도 괜찮게 짜라고 적어요.[^idem]

두 번 돌아도 괜찮게 짠다는 게 무슨 뜻인지 어제 주문 20건으로 해 볼게요. 아래 그림에서 두 방식의 월요일 칸을 보세요.

![위아래 두 줄. 위 줄 더하기: 정리표 월요일 칸 0 → 1번 실행 → 20 → 2번 실행 → 빨간 40 ✗. 아래 줄 덮어쓰기: 0 → 1번 실행 → 20 → 2번 실행 → 20 ✓.](img/25/k8s25-idem.svg)
**그림 8.** 더하는 프로그램은 두 번 돌면 40건이 되고 덮어쓰는 프로그램은 두 번 돌아도 20건이에요.
{ .fig-cap }

"어제 주문 수를 월요일 칸에 더한다"로 짜면 두 번 돌 때 숫자가 두 배가 돼요. "월요일 칸을 어제 주문 수로 채운다"로 짜면 몇 번 돌아도 20건이에요. 몇 번을 해도 결과가 같은 이 성질을 **멱등성**(idempotency)이라고 해요. Job과 CronJob에 맡기는 프로그램은 멱등하게 짜 두면 다시 하기와 겹치기를 걱정하지 않아도 돼요.

??? info "심화: 끝난 Job은 언제 치우나요?"
    끝난 Job과 파드는 기록을 볼 수 있게 남아 있어요. 쌓이기만 하면 목록이 길어져서 치우는 방법이 두 가지 있어요.

    Job에 `ttlSecondsAfterFinished`를 적으면 Job이 끝나고 그만큼 시간이 지났을 때 Job과 파드를 함께 지워요.[^ttl] CronJob은 지난 Job을 몇 개까지 남길지를 `successfulJobsHistoryLimit`과 `failedJobsHistoryLimit`으로 정해요. 그보다 오래된 Job은 CronJob 컨트롤러가 지워요.[^cron]

    3절에서는 파드가 실패하면 Job이 새 파드를 만든다고 했어요. `restartPolicy: OnFailure`로 적으면 같은 파드 안에서 컨테이너만 다시 시작해요. 어느 쪽이든 다시 한 횟수는 `backoffLimit`으로 세요.[^backoff]

## 정리

정리 프로그램을 Deployment로 띄우면 일을 마치고 끝나도 다시 시작해요. Deployment는 떠 있는 파드 수를 지키기 때문이에요. 끝나는 일은 Job에 맡겨요. Job은 성공한 파드 수를 지켜서 성공하면 완료로 적고 멈춰요.

Job은 실패하면 `backoffLimit`만큼 새 파드로 다시 해 보고 그래도 안 되면 실패로 적어요. 큰 일은 `completions`와 `parallelism`으로 여러 파드에 나눠요. 밤마다 도는 일은 CronJob이 시간표대로 Job을 만들어 맡겨요. 같은 일이 두 번 돌 수 있으니 프로그램은 몇 번 돌아도 결과가 같게 짜요.

다음 [26편](26-hpa.md)에서는 주문이 몰릴 때 파드 수를 저절로 늘리는 방법을 볼게요.

### 새로 나온 말

- **Job**: 끝나는 일을 맡는 매니페스트 종류. 성공한 파드 수를 세다가 정한 수에 닿으면 완료로 적고 멈춰요.
- **종료 코드**: 프로그램이 끝나며 남기는 숫자. 0이면 성공이에요.
- **backoffLimit**: Job이 실패한 일을 다시 해 볼 횟수. 2로 적으면 두 번까지 다시 해요.
- **completions와 parallelism**: 성공해야 할 파드 수와 한꺼번에 띄울 파드 수. 일주일 치 정리는 7과 3이었어요.
- **CronJob**: 시간표대로 Job을 만드는 매니페스트 종류. `"0 2 * * *"`는 날마다 새벽 2시예요.
- **멱등성**: 몇 번을 해도 결과가 같은 성질. 월요일 칸을 덮어쓰는 정리 프로그램은 두 번 돌아도 20건이에요.

[^restart]: 파드의 `restartPolicy`는 Always, OnFailure, Never 가운데 하나예요. Deployment의 파드 템플릿에는 Always만 쓸 수 있어서 컨테이너가 성공으로 끝나도 다시 시작해요. 다시 시작할 때 기다리는 시간은 점점 늘어나고 위쪽 한계가 있어요. <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy>, <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#pod-template>
[^job]: Job의 파드 템플릿에는 `restartPolicy`로 Never나 OnFailure만 쓸 수 있어요. <https://kubernetes.io/docs/concepts/workloads/controllers/job/>
[^backoff]: 공식 문서는 `backoffLimit`을 "Job을 실패로 보기 전에 다시 해 볼 횟수"라고 적어요. 적지 않으면 기본값을 쓰고 다시 할 때마다 기다리는 시간이 늘어나요. 기본값과 기다리는 시간은 버전에 따라 달라질 수 있으니 문서를 확인하세요. <https://kubernetes.io/docs/concepts/workloads/controllers/job/#pod-backoff-failure-policy>
[^indexed]: 번호는 파드 안에서 `JOB_COMPLETION_INDEX`라는 환경 변수로 읽을 수 있어요. <https://kubernetes.io/docs/concepts/workloads/controllers/job/#completion-mode>
[^cron]: <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/>
[^concurrency]: <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#concurrency-policy>
[^idem]: CronJob 문서는 한 시각에 Job이 둘 생기거나 하나도 안 생기는 드문 경우가 있다고 적고 Job을 멱등하게 짜라고 해요. Job 문서도 프로그램이 새 파드에서 다시 시작되는 경우를 견디게 짜라고 적어요. <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#cron-job-limitations>, <https://kubernetes.io/docs/concepts/workloads/controllers/job/#handling-pod-and-container-failures>
[^ttl]: <https://kubernetes.io/docs/concepts/workloads/controllers/ttlafterfinished/>
