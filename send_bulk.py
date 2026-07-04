"""
여러 명에게 이메일을 보내는 벌크 메일 발송 스크립트.

사용 흐름:
  1) recipients.csv 에 수신자 목록 작성 (email, name, ... 컬럼 자유)
  2) 아래 설정 상수에 발신 계정/앱 비밀번호 직접 입력
  3) python send_bulk.py

Gmail 을 쓴다면 "앱 비밀번호"가 필요합니다(2단계 인증 켠 뒤 발급).
  https://myaccount.google.com/apppasswords
"""

import csv
import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import formataddr

# ─────────────────────────────────────────────────────────────
# 설정 (아래 값을 직접 채워 넣으세요)
# ─────────────────────────────────────────────────────────────
SMTP_HOST = "smtp.example.com"           # SMTP 서버 주소
SMTP_PORT = 587                          # 587=STARTTLS, 465=SSL
SMTP_USER = "your_account@example.com"   # 발신 이메일
SMTP_PASS = "your_password_here"         # 비밀번호 / 앱 비밀번호
SENDER_NAME = "보내는 사람 이름"          # 수신자에게 표시될 발신자 이름 (빈 문자열이면 주소만 표시)

# config.py 가 있으면 위 예시값을 실제값으로 덮어씀 (config.py 는 .gitignore 처리)
try:
    from config import *  # noqa: F401,F403
except ImportError:
    pass

RECIPIENTS_CSV = "recipients.csv"   # email, data1~data10 컬럼 사용 가능(data는 모두 선택)
# 제목/본문에서 {data1} ~ {data10} 치환 가능.
# CSV에 없는 컬럼을 써도 빈 문자열로 처리됩니다.
SUBJECT = "[SCG] 8월 22일(토) SCG 홈커밍 데이에 초대합니다!"
BODY = """\
안녕하세요! {data1} 선배님 

현임 시스템 컨설턴트 그룹(SCG) 회장 26기 장재원입니다.

그동안 잘 지내셨나요? 2022년을 마지막으로 홈커밍데이를 개최하고, 4년만에 다시 홈커밍데이를 열게 되었습니다. 오랫동안 선배 회원님들을 못 만나뵌 만큼, 알찬 내용으로 준비를 하려고 합니다. 

행사 일정은 아래와 같습니다. 

* 일시: 8/22 (토) 15:30-20:30
* 장소: 성균관대학교 자연과학캠퍼스 및 인근 식당

(상세 일정표와 장소는 추후 안내드리겠습니다!)

바쁘시겠지만 참석하시어 저희가 소소하게 준비한 발표 들어주시고 끝나면 같이 예약한 식당으로 이동하여 저녁식사를 할 계획입니다.

지난 몇 년간 찾아뵙지 못하여 아쉬운 점이 많았었는 데, 이번 행사를 통해 선후배간의 결합을 더 강화하는 계기가 되었으면 합니다. 관련해서 아래 링크에서 연락처 남겨 주시고 간단한 설문조사 해주시면 감사하겠습니다!

https://scg.sh/homecoming-apply-2026

또한 저희는 80명 이상의 SCG 동문이 참여 중인 SCG 오픈채팅방을 운영하고 있습니다. SCG 소식이 궁금하시면 언제든지 참여해 주세요!

https://open.kakao.com/o/g0Gwco3d

저희 SCG 홈페이지를 최근에 리뉴얼하였습니다! 한 번 방문해 주시면 감사하겠습니다!

https://scg.skku.ac.kr

감사합니다. 홈커밍 데이 때 뵙겠습니다!

장재원 올림

시스템 컨설턴트 그룹
성균관대학교 소프트웨어대학 (16419) 경기도 장안구 서부로 2206 제1공학관 22221
Contact: scg@scg.skku.ac.kr
"""

# 치환 가능한 선택 필드 목록 (CSV에 없으면 빈 문자열로 채움)
OPTIONAL_FIELDS = [f"data{i}" for i in range(1, 11)]

SEND_DELAY_SEC = 1.0   # 각 메일 사이 간격(초). 스팸 차단/전송 제한 회피용
DRY_RUN = False         # True면 실제 발송하지 않고 미리보기만 출력


def load_recipients(path):
    """CSV에서 수신자 목록을 읽어 딕셔너리 리스트로 반환."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    valid = []
    for i, row in enumerate(rows, start=2):  # 2 = 헤더 다음 줄부터
        email = (row.get("email") or "").strip()
        if not email or "@" not in email:
            print(f"  [건너뜀] {i}번째 줄: 이메일 형식 오류 -> {row}")
            continue
        row["email"] = email
        valid.append(row)
    return valid


def build_message(row):
    """수신자 한 명에 대한 EmailMessage 생성 (개인화 치환 포함)."""
    # name, data1~data10 은 CSV에 없어도 빈 문자열로 채워 KeyError 방지
    fields = {key: "" for key in OPTIONAL_FIELDS}
    fields.update(row)
    msg = EmailMessage()
    msg["From"] = formataddr((SENDER_NAME, SMTP_USER))
    msg["To"] = row["email"]
    msg["Subject"] = SUBJECT.format(**fields)
    msg.set_content(BODY.format(**fields))
    return msg


def connect():
    """포트에 맞춰 SMTP 연결 후 로그인된 서버 객체 반환."""
    ctx = ssl.create_default_context()
    if SMTP_PORT == 465:
        server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ctx)
    else:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls(context=ctx)
    server.login(SMTP_USER, SMTP_PASS)
    return server


def main():
    recipients = load_recipients(RECIPIENTS_CSV)
    print(f"수신자 {len(recipients)}명 로드됨. DRY_RUN={DRY_RUN}\n")
    if not recipients:
        return

    server = None if DRY_RUN else connect()
    sent, failed = 0, 0

    try:
        for idx, row in enumerate(recipients, start=1):
            try:
                msg = build_message(row)
                prefix = f"[{idx}/{len(recipients)}] {row['email']}"
                if DRY_RUN:
                    print(f"{prefix}  (미리보기)")
                    print(f"    제목: {msg['Subject']}")
                else:
                    server.send_message(msg)
                    print(f"{prefix}  [OK] 발송 완료")
                    sent += 1
                    time.sleep(SEND_DELAY_SEC)
            except Exception as e:
                failed += 1
                print(f"[{idx}] {row.get('email')}  [X] 실패: {e}")
    finally:
        if server:
            server.quit()

    if DRY_RUN:
        print("\nDRY_RUN 모드입니다. 실제로 보내려면 DRY_RUN = False 로 바꾸세요.")
    else:
        print(f"\n완료: 성공 {sent}건, 실패 {failed}건")


if __name__ == "__main__":
    main()
