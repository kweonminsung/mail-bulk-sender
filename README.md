# mail-bulk-sender

CSV 수신자 목록을 기반으로 여러 명에게 이메일을 보내는 간단한 벌크 메일 발송 스크립트입니다.

## 특징

- CSV 파일로 수신자 관리 (`email`, `data1`~`data10`)
- 제목/본문에 `{data1}`~`{data10}` 개인화 치환 (CSV에 없는 컬럼은 빈 문자열 처리)
- 발신자 표시 이름 지정 가능
- `DRY_RUN` 모드로 실제 발송 전 미리보기
- 표준 라이브러리만 사용 (외부 의존성 없음)

## 준비

[uv](https://docs.astral.sh/uv/)가 필요합니다.

### 1. 설정값 입력

`config.py` 파일을 만들어 실제 발신 계정 정보를 넣습니다 (이 파일은 git에 커밋되지 않습니다).

```python
# config.py
SMTP_HOST = "smtp.example.com"
SMTP_PORT = 587                       # 587=STARTTLS, 465=SSL
SMTP_USER = "your_account@example.com"
SMTP_PASS = "your_password_here"      # 비밀번호 / 앱 비밀번호
SENDER_NAME = "보내는 사람 이름"        # 수신자에게 표시될 이름
```

> `config.py`가 없으면 `send_bulk.py` 상단의 예시값이 사용됩니다.
> Gmail을 쓴다면 [앱 비밀번호](https://myaccount.google.com/apppasswords)가 필요합니다.

### 2. 수신자 목록 작성

`recipients.csv` 파일에 수신자를 입력합니다. `email`은 필수, `data1`~`data10`은 선택입니다.

```csv
email,data1,data2
hong@example.com,홍길동,주문번호123
kim@example.com,김철수,주문번호456
```

### 3. 제목/본문 편집

`send_bulk.py`의 `SUBJECT`, `BODY`를 원하는 내용으로 수정합니다. `{data1}` 같은 자리표시자는 각 수신자의 CSV 값으로 치환됩니다.

## 사용법

먼저 미리보기(실제 발송 안 함)로 확인합니다. `send_bulk.py`의 `DRY_RUN = True` 상태에서:

```bash
uv run python send_bulk.py
```

문제 없으면 `DRY_RUN = False`로 바꾼 뒤 다시 실행하면 실제로 발송됩니다.

## 주의

- `recipients.csv`(수신자 개인정보)와 `config.py`(비밀번호)는 git에 커밋되지 않습니다.
- 대량 발송 시 `SEND_DELAY_SEC`(기본 1초) 간격으로 전송 제한/스팸 차단을 피합니다.
