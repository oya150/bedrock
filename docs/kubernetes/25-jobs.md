# Job과 CronJob: 끝나는 일 맡기기

웹 서버는 요청을 기다리며 계속 떠 있어요. 그런데 할 일을 마치면 끝나야 하는 프로그램도 있어요. 밤마다 하루치 접속 기록을 세어 결과 파일을 남기는 프로그램이 그래요. 이런 프로그램을 웹 서버처럼 Deployment(파드를 정한 개수만큼 늘 띄워 두는 매니페스트, [7편](07-reconcile-loop.md))로 띄우면 어떻게 될까요? 끝나자마자 다시 떠서 같은 일을 또 해요.

이 편의 질문은 하나예요. **할 일을 마치면 끝나야 하는 프로그램은 쿠버네티스에 어떻게 맡길까요?** 답을 미리 말하면 한 번 끝내는 일은 Job에 맡기고 정해진 시각마다 하는 일은 CronJob에 맡겨요. 그리고 같은 일이 두 번 돌아도 결과가 같게 짜 둬요.

!!! abstract "이 글에서 알게 되는 것"
    1. Deployment는 파드가 끝나도 다시 띄워요. Job은 성공한 파드를 세다가 정한 수에 닿으면 완료로 적고 멈춰요.
    2. Job은 실패한 일을 정해 둔 횟수까지 새 파드로 다시 해요. CronJob은 시간표에 맞춰 Job을 하나씩 만들어요.
    3. 다시 하기와 겹치기 때문에 같은 일이 두 번 돌 수 있어요. 그래서 몇 번 돌아도 결과가 같게 짜요.

## 1. Deployment는 끝난 파드를 다시 띄워요

예시는 하루치 접속 기록을 세어 결과 파일을 남기는 프로그램 `daily-report`예요. 이미지는 `report:1.0`이고 일을 마치는 데 몇십 초면 돼요. 이 프로그램을 Deployment에 `replicas: 1`로 적어 띄우면 몇 분 뒤 이렇게 보여요.

```text
$ kubectl get pods
NAME                            READY   STATUS             RESTARTS      AGE
daily-report-6b8d9f7c5d-x2kqp   0/1     CrashLoopBackOff   3 (20s ago)   3m
```

`RESTARTS`가 3이에요. 프로그램은 일을 마치고 잘 끝났는데 쿠버네티스가 세 번 더 띄웠어요. 결과 파일도 네 번 만들어졌어요. 다시 띄우는 간격이 점점 길어지는 중이라 상태가 `CrashLoopBackOff`로 보여요.

까닭은 Deployment가 지키는 원하는 상태에 있어요. Deployment의 원하는 상태는 "파드 1개가 늘 떠 있다"예요. 웹 서버라면 맞는 말이에요. 웹 서버가 끝났다면 뭔가 잘못된 거니까요. 그래서 Deployment의 파드는 컨테이너가 끝나면 언제나 다시 시작하도록 정해져 있어요.[^restart] `daily-report`가 바라는 상태는 달라요. "한 번 성공하고 끝난다"예요.

## 2. Job은 성공한 파드를 세다가 다 차면 멈춰요

같은 프로그램을 이번에는 이렇게 적어요.

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: daily-report
spec:
  backoffLimit: 2          # 실패하면 두 번까지 다시 해요 (3절)
  template:                # 파드 템플릿
    spec:
      containers:
      - name: report
        image: report:1.0
      restartPolicy: Never # 끝나도 그 자리에서 다시 시작하지 않아요
```

파드 템플릿은 파드를 찍어 내는 틀이에요([8편](08-rolling-update.md)). 이렇게 끝나는 일을 맡는 매니페스트 종류를 **Job**이라고 해요.[^job]

Job도 컨트롤러(원하는 상태와 지금 상태를 계속 비교해서 맞추는 프로그램)가 맡아요. Job 컨트롤러는 파드를 하나 만들고 끝나기를 기다려요. 프로그램은 끝나면서 숫자 하나를 남기는데 이걸 종료 코드라고 해요. 0이면 성공이고 다른 숫자면 실패예요. 종료 코드가 0이면 Job은 "성공 1개"를 적고 더는 파드를 만들지 않아요.

아래 그림은 같은 프로그램이 끝난 다음 두 컨트롤러가 하는 일이에요. 이 편에서 화살표는 늘 "그다음에 일어나는 일"을 뜻해요.

![두 칸이 나란히 있다. 왼쪽 Deployment 칸: 위에 원하는 상태 늘 1개. 파드 끝남에서 화살표가 다시 시작으로 가고 다시 시작에서 굽은 화살표가 파드 끝남으로 돌아온다. 오른쪽 빨간 Job 칸: 위에 원하는 상태 성공 1개. 파드 끝남 종료 코드 0에서 빨간 화살표가 빨간 완료로 간다.](img/25/k8s25-job.svg)
**그림 1.** 같은 프로그램이 끝나도 Deployment는 다시 띄우고 Job은 완료로 적고 멈춰요.
{ .fig-cap }

두 컨트롤러 모두 원하는 상태와 지금 상태를 비교해요. 다른 건 세는 대상이에요. Deployment는 떠 있는 파드를 세고 Job은 성공한 파드를 세요. 성공이 1개가 되면 원하는 상태에 닿았으니 할 일이 없어요.

```text
$ kubectl get jobs
NAME           COMPLETIONS   DURATION   AGE
daily-report   1/1           31s        2m
```

끝난 파드는 바로 지우지 않고 남겨 둬요. 그래서 일이 끝난 다음에도 `kubectl logs`로 그 파드가 남긴 기록을 볼 수 있어요.

## 3. 실패하면 정해 둔 횟수까지 새 파드로 다시 해요

어느 밤 `daily-report`가 접속 기록이 든 저장소에 닿지 못하고 종료 코드 1로 끝났어요. 저장소가 잠깐 다시 시작하는 중이었어요. 이런 실패는 조금 있다가 다시 하면 대개 풀려요.

Job은 파드가 실패하면 새 파드를 만들어 다시 해요. 몇 번까지 다시 할지는 2절 매니페스트의 `backoffLimit`에 적어요. 2를 적으면 처음 한 번에 더해 두 번까지 다시 해요. 다시 할 때마다 조금씩 더 오래 기다렸다가 새 파드를 만들어요.[^backoff]

```text
파드 1: 종료 코드 1   → 실패 1번
파드 2: 종료 코드 1   → 실패 2번 (조금 더 기다렸다가)
파드 3: 종료 코드 0   → 성공 1/1, Job 완료
```

세 번째 파드도 실패했다면 Job은 실패로 적고 멈춰요. 그다음은 사람이 기록을 보고 까닭을 찾을 차례예요. 끝을 정해 두는 까닭은 버그예요. 코드에 버그가 있으면 몇 번을 다시 해도 실패하는데 그런 파드가 밤새 저장소를 두드리게 둘 수는 없어요.

## 4. CronJob은 시간표마다 Job을 하나씩 만들어요

`daily-report`는 밤마다 돌아야 해요. 사람이 밤마다 Job을 보낼 수는 없으니 시간표를 적어 두면 그 시각마다 Job을 만들어 주는 매니페스트 종류를 써요. 이걸 **CronJob**이라고 해요.

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: daily-report
spec:
  schedule: "0 2 * * *"      # 분 시 날짜 달 요일 → 날마다 2시 0분
  timeZone: "Asia/Seoul"
  jobTemplate:               # 시각마다 만들 Job의 틀
    spec:
      backoffLimit: 2
      template:
        ...                  # 2절의 파드 템플릿 그대로
```

`schedule`의 다섯 칸은 차례로 분, 시, 날짜, 달, 요일이에요. `*`는 "아무 값이나"라는 뜻이라 `"0 2 * * *"`는 날마다 2시 0분이에요. 리눅스에서 오래 써 온 cron이라는 프로그램의 적는 법을 그대로 따라요. `timeZone`을 비우면 CronJob 컨트롤러가 도는 컴퓨터의 시간대를 따르니 적어 두는 편이 헷갈리지 않아요.[^cron]

CronJob 컨트롤러는 시각이 올 때마다 `jobTemplate`으로 Job을 하나 만들어요. 아래 그림에서 날마다 생긴 Job과 그 아래 파드를 보세요.

![왼쪽 CronJob daily-report 상자에서 가로줄이 오른쪽으로 뻗고 줄 위에 1일 2시, 2일 2시, 3일 2시 점이 있다. 점마다 아래로 화살표가 Job 상자로, 다시 파드 상자로 이어진다. 3일 2시와 그 Job과 파드가 빨갛다.](img/25/k8s25-cron.svg)
**그림 2.** CronJob은 날마다 2시에 Job을 하나 만들고 Job은 저마다 파드를 만들어요.
{ .fig-cap }

CronJob은 파드를 직접 만들지 않아요. 시각을 지키는 일은 CronJob이 맡고 성공할 때까지 다시 하는 일은 Job이 맡아요. 그래서 3절의 `backoffLimit`도 `jobTemplate` 안에 적어요.

## 5. 같은 일이 두 번 돌아도 결과가 같게 짜요

Job과 CronJob을 써도 같은 일이 두 번 도는 경우가 남아요. 셋을 들어 볼게요.

- 파드가 결과 파일을 다 쓰고 끝나기 직전에 노드가 꺼지면 Job은 실패로 보고 새 파드로 처음부터 다시 해요.
- 앞 Job이 길어져 다음 시각까지 안 끝나면 CronJob은 기본 설정에서 새 Job을 함께 돌려요. `concurrencyPolicy: Forbid`를 적으면 새 Job을 건너뛰어요.[^concurrency]
- 드물게 CronJob이 한 시각에 Job을 둘 만들 수도 있어요.

그래서 쿠버네티스 문서도 이런 일은 두 번 돌아도 괜찮게 짜라고 해요.[^idem] 같은 일을 여러 번 해도 한 번 한 것과 결과가 같은 성질을 **멱등성**이라고 해요. 분산 시스템에서 답이 없어 요청을 다시 보낼 때 나오는 그 성질이에요([분산 시스템 2편](../distributed/02-retry-idempotency.md)).

`daily-report`에서는 결과를 적는 방식에서 갈려요. 아래 코드는 같은 하루치 결과를 두 방식으로 두 번 적어요.

```python
from pathlib import Path

def append_report(day, count):
    with open("report.csv", "a") as f:                         # 한 파일에 한 줄 덧붙이기
        f.write(f"{day},{count}\n")

def write_report(day, count):
    Path(f"report-{day}.csv").write_text(f"{day},{count}\n")   # 날짜 이름 파일에 덮어쓰기

for _ in range(2):                                             # 같은 일이 두 번 돌았어요
    append_report("2026-12-10", 85)
    write_report("2026-12-10", 85)
```

덧붙이는 쪽 `report.csv`에는 `2026-12-10,85`가 두 줄 남아서 하루 접속이 170으로 읽혀요. 덮어쓰는 쪽 `report-2026-12-10.csv`에는 한 줄만 남아요. 아래 그림에서 두 번째 실행 뒤를 보세요.

![위아래 두 줄. 위 줄 덧붙이기: 빈 파일, 화살표 1번 실행, 한 줄 든 파일, 화살표 2번 실행, 빨간 두 줄 든 파일과 빨간 2줄. 아래 줄 덮어쓰기: 빈 파일, 화살표 1번 실행, 한 줄 든 파일, 화살표 2번 실행, 한 줄 든 파일과 1줄.](img/25/k8s25-idem.svg)
**그림 3.** 덧붙이는 프로그램은 두 번 돌면 줄이 둘이 되고 덮어쓰는 프로그램은 몇 번 돌아도 한 줄이에요.
{ .fig-cap }

"어제 결과를 더한다"로 짜면 두 번 돌 때 틀리고 "어제 자리를 어제 결과로 채운다"로 짜면 몇 번 돌아도 맞아요. 데이터베이스에 적는다면 날짜를 기본 키(행마다 겹치지 않는 값, [데이터베이스 2편](../database/02-keys-join.md))로 두고 같은 날짜 행을 덮어쓰면 같은 효과가 나요.

??? info "심화: 큰 일을 여러 파드에 나누거나 끝난 Job을 치우려면"
    파드 하나로는 너무 오래 걸리는 큰 일을 맡기거나 끝난 Job이 쌓여 목록이 길어질 때 보는 칸이에요.

    일주일치 기록을 다시 세는 일처럼 크면 Job 하나에 파드 여럿을 띄워요. `completions`에 성공해야 할 파드 수를, `parallelism`에 한꺼번에 띄울 파드 수를 적어요. `completions: 7`, `parallelism: 3`이면 셋씩 돌려서 성공이 7개가 되면 완료예요. `completionMode: Indexed`를 적으면 파드마다 0부터 6까지 번호를 줘서 프로그램이 자기 몫(하루씩)을 골라요.[^indexed]

    끝난 Job과 파드는 기록을 보라고 남아 있어서 쌓여요. Job에 `ttlSecondsAfterFinished`를 적으면 끝나고 그만큼 지난 뒤 지워요.[^ttl] CronJob은 `successfulJobsHistoryLimit`과 `failedJobsHistoryLimit`으로 지난 Job을 몇 개까지 남길지 정해요.[^cron]

## 정리

할 일을 마치면 끝나야 하는 프로그램을 Deployment로 띄우면 끝나도 다시 떠요. Deployment는 떠 있는 파드 수를 지키기 때문이에요. 이런 일은 Job에 맡겨요. Job은 성공한 파드 수를 세다가 정한 수에 닿으면 완료로 적고 멈춰요. 실패하면 `backoffLimit`까지 새 파드로 다시 해요. 밤마다 하는 일은 CronJob이 시간표대로 Job을 만들어 맡겨요.

다시 하기와 겹치기 때문에 같은 일이 두 번 돌 수 있어요. 그래서 Job에 맡기는 프로그램은 더하지 않고 덮어쓰도록 짜서 몇 번 돌아도 결과가 같게 해요.

여기까지는 파드 수가 정해져 있었어요. 다음 편에서는 이 물음을 다뤄요. 파드가 바빠지면 쿠버네티스는 파드를 몇 개로 늘릴지 어떻게 정할까요?

### 새로 나온 말

- **Job**: 끝나는 일을 맡는 매니페스트 종류. 성공한 파드를 세다가 정한 수에 닿으면 완료로 적고 멈춰요. `daily-report`는 성공 `1/1`로 끝났어요.
- **CronJob**: 시간표대로 Job을 만드는 매니페스트 종류. `"0 2 * * *"`는 날마다 2시 0분이에요.
- **멱등성**(idempotence): 같은 일을 여러 번 해도 한 번 한 것과 결과가 같은 성질. 날짜 이름 파일에 덮어쓰는 `daily-report`는 두 번 돌아도 한 줄이었어요.

[^restart]: 파드의 `restartPolicy`는 Always, OnFailure, Never 가운데 하나예요. Deployment의 파드 템플릿에는 Always만 쓸 수 있어서 컨테이너가 성공으로 끝나도 다시 시작해요. 다시 시작할 때 기다리는 시간은 점점 늘어나고 위쪽 한계가 있어요. <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy>, <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#pod-template>
[^job]: Job의 파드 템플릿에는 `restartPolicy`로 Never나 OnFailure만 쓸 수 있어요. OnFailure를 적으면 새 파드 대신 같은 파드 안에서 컨테이너를 다시 시작하고 이것도 `backoffLimit`으로 세요. <https://kubernetes.io/docs/concepts/workloads/controllers/job/>
[^backoff]: `backoffLimit`은 Job을 실패로 보기 전에 다시 해 볼 횟수예요. 적지 않으면 기본값을 쓰고 다시 할 때마다 기다리는 시간이 늘어나요. 기본값은 버전에 따라 다를 수 있으니 문서를 확인하세요. <https://kubernetes.io/docs/concepts/workloads/controllers/job/#pod-backoff-failure-policy>
[^cron]: <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/>
[^concurrency]: `concurrencyPolicy`는 Allow(기본), Forbid, Replace 가운데 하나예요. Replace는 앞 Job을 멈추고 새 Job을 돌려요. <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#concurrency-policy>
[^idem]: CronJob 문서는 한 시각에 Job이 둘 생기거나 하나도 안 생기는 드문 경우가 있다고 적고 Job을 멱등하게 짜라고 해요. Job 문서도 프로그램이 새 파드에서 다시 시작되는 경우를 견디게 짜라고 해요. <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#cron-job-limitations>, <https://kubernetes.io/docs/concepts/workloads/controllers/job/#handling-pod-and-container-failures>
[^indexed]: 번호는 파드 안에서 `JOB_COMPLETION_INDEX`라는 환경 변수로 읽어요. <https://kubernetes.io/docs/concepts/workloads/controllers/job/#completion-mode>
[^ttl]: <https://kubernetes.io/docs/concepts/workloads/controllers/ttlafterfinished/>
