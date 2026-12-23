# 가요톱10 곡 가사 링크·곡 ID·작사/작곡 데이터셋

원본: `repo/data/gayotopten/songs_catalog.csv` 603곡 (GTT-0001~GTT-0603).
가사 전체 텍스트는 수집하지 않았습니다. 곡마다 가사/곡 정보 페이지 링크와
플랫폼 곡 ID, 작사·작곡·편곡 정보만 담았습니다.

## 파일

- `lyrics_links.csv` — UTF-8 BOM, 603행
- `lyrics_links.json` — 같은 내용의 JSON 배열
- 수집 스크립트: `../collect_lyrics_links.py` (중간 저장 `../work/state.jsonl`, 재실행 시 이어서 수집)
- 2차 수집 스크립트: `../retry_unmatched.py` (미매칭/단일 플랫폼 곡의 변형 쿼리, 크레딧 보완)
- 검증 스크립트: `../validate_and_readme.py`

## 수집 방법

- 멜론: 곡 검색(`melon.com/search/song`)에서 제목+가수 정확 매칭 후
  곡 상세(`melon.com/song/detail.htm?songId=…`)에서 작사/작곡/편곡·앨범 수집.
  가사 페이지 링크는 곡 상세 URL입니다.
- 지니: 곡 검색(`genie.co.kr/search/searchSong`)에서 제목+가수 정확 매칭,
  링크는 곡 정보(`genie.co.kr/detail/songInfo?xgnm=…`)입니다.
  지니 상세에는 작사/작곡이 표시되지 않아 크레딧은 멜론 기준입니다
  (`credits_source` 컬럼).
- 벅스: 2026-12-23 접속 시도 시 응답 없이 연결이 종료되어(봇 차단 추정)
  규칙에 따라 해당 플랫폼 수집을 중단했습니다. `bugs_*` 컬럼은 비어 있습니다.
- 매칭 규칙: 제목·가수 정규화(공백/문장부호 제거, 괄호 부제·feat 분리) 후
  정확히 일치하거나, 제목 베이스 일치 + 가수 포함 관계일 때만 매칭으로 인정.
  같은 제목의 다른 가수 곡만 있으면 `ambiguous`, 없으면 `not_found`로 남기고
  억지로 채우지 않았습니다. Inst./MR/반주 버전은 제외했습니다.
  같은 곡의 여러 앨범 버전 중에서는 베스트/라이브/기념 앨범을 감점해
  원 앨범에 가까운 버전을 골랐습니다.
- 2차 수집: 미매칭/단일 플랫폼 곡은 각주 표기([3] 등) 제거, 영문 그룹명
  한글 표기 별칭(UP=유피, ZAM=잼, N.EX.T=넥스트 등), 제목 유사도 매칭으로
  재시도했습니다(`match_note`에 retry 사유 기록). 멜론 상세에 크레딧이 없는
  곡은 같은 곡의 다른 멜론 버전 상세에서 크레딧을 보완했습니다
  (`credits_source=melon_other_version:<곡ID>`).
- 요청 간격: 동시 4개, 호스트별 요청 시작 간격 0.30초 이상.
  403/429 발생 시 해당 플랫폼 중단 로직 포함(이번 실행에서는 발생 없음).

## 커버리지 (603곡 기준)

| 항목 | 곡 수 |
| --- | --- |
| 멜론 매칭 | 572 |
| 지니 매칭 | 578 |
| 벅스 매칭 | 0 (차단으로 중단) |
| 양쪽 모두 매칭 (`matched_both`) | 569 |
| 멜론만 (`matched_melon_only`) | 3 |
| 지니만 (`matched_genie_only`) | 9 |
| 애매 (`ambiguous`) | 18 |
| 미발견 (`not_found`) | 4 |
| 작사 확보 | 555 |
| 작곡 확보 | 557 |
| 작사+작곡 모두 확보 | 555 |
| 편곡 확보 | 422 |

## 미매칭 곡 (22곡)

- GTT-0099 너의 마음을 내게 준다면 — 최연제 (1993|1994, 최고 1위) [ambiguous]
- GTT-0105 인디언 인형처럼 — 나미 (1990, 최고 1위) [ambiguous]
- GTT-0139 사랑은 창밖의 빗물같아요 — 양수경 (1989|1990, 최고 1위) [ambiguous]
- GTT-0187 사랑했는데 — 하춘화 (1982, 최고 1위) [ambiguous]
- GTT-0250 바람난 여자 — 투투 (1995, 최고 2위) [ambiguous]
- GTT-0293 의미 없는 시간 — 최민수 (1995, 최고 3위) [ambiguous]
- GTT-0326 바람난 남자 — 투투 (1995, 최고 3위) [ambiguous]
- GTT-0346 백일째 만남 — 룰라 (1994, 최고 4위) [not_found]
- GTT-0351 열여섯 스물 — 주주클럽 (1997, 최고 4위) [ambiguous]
- GTT-0366 천사의 시 — 양파 (1997, 최고 4위) [ambiguous]
- GTT-0404 가솔린 — 지누션 (1997, 최고 5위) [ambiguous]
- GTT-0419 사랑의 대화 — 이정석 조갑경 (1989, 최고 5위) [ambiguous]
- GTT-0420 난 단지 나을 뿐 — 미스터 투 (1994, 최고 5위) [not_found]
- GTT-0432 폼생폼사 — 젝스키스 (1997, 최고 6위) [ambiguous]
- GTT-0435 쇼 — 김원준 (1996, 최고 6위) [ambiguous]
- GTT-0509 파라다이스 — 모노 (1994, 최고 8위) [ambiguous]
- GTT-0511 느낌만으로 — 박지원 (1995, 최고 8위) [ambiguous]
- GTT-0527 바우와우 — IDOL (1996, 최고 8위) [not_found]
- GTT-0540 어제와 같은 오늘 — 노이즈 (1995, 최고 8위) [ambiguous]
- GTT-0551 지금 이대로 — US (1996, 최고 9위) [ambiguous]
- GTT-0571 내게 남은 사랑을 드릴게요 — 장혜리 (1989, 최고 9위) [ambiguous]
- GTT-0600 캣츠 아이 — 김지현 [15] (1997, 최고 10위) [not_found]

## 한쪽 플랫폼만 매칭된 곡 (12곡)

- GTT-0119 , 민해경 내 인생은 나의 것 — 김현준 (1983, 최고 1위) [matched_melon_only]
- GTT-0154 눈물의 블루스 — 주현미 (1987, 최고 1위) [matched_genie_only]
- GTT-0263 사랑할거야 — 이상은 (1990, 최고 2위) [matched_genie_only]
- GTT-0364 못난이 컴플렉스 — 영턱스클럽 (1997, 최고 4위) [matched_melon_only]
- GTT-0378 그대 품에서 잠들었으면 — 박정수 (1991, 최고 4위) [matched_genie_only]
- GTT-0391 풍요속 빈곤 — 김부용 (1996, 최고 5위) [matched_genie_only]
- GTT-0396 아스피린 — 걸 (1996, 최고 5위) [matched_genie_only]
- GTT-0408 째즈 카페 — 신해철 (1991, 최고 5위) [matched_melon_only]
- GTT-0454 사랑살이 — 한마음 (1987, 최고 6위) [matched_genie_only]
- GTT-0464 메모리즈 — 사준 (1997, 최고 7위) [matched_genie_only]
- GTT-0519 한사람을 위한 마음 — 이오공감 (1992|1993, 최고 8위) [matched_genie_only]
- GTT-0580 첫사랑 — 콜라 (1998, 최고 9위) [matched_genie_only]

## 작사/작곡 중 하나라도 없는 곡 (48곡)

- GTT-0061 걸어서 하늘까지 — 장현철 (1993, 최고 1위) [matched_both]
- GTT-0099 너의 마음을 내게 준다면 — 최연제 (1993|1994, 최고 1위) [ambiguous]
- GTT-0105 인디언 인형처럼 — 나미 (1990, 최고 1위) [ambiguous]
- GTT-0139 사랑은 창밖의 빗물같아요 — 양수경 (1989|1990, 최고 1위) [ambiguous]
- GTT-0152 아파트 — 윤수일 밴드 (1984, 최고 1위) [matched_both]
- GTT-0154 눈물의 블루스 — 주현미 (1987, 최고 1위) [matched_genie_only]
- GTT-0187 사랑했는데 — 하춘화 (1982, 최고 1위) [ambiguous]
- GTT-0231 아름다워 — 윤수일 밴드 (1984, 최고 1위) [matched_both]
- GTT-0250 바람난 여자 — 투투 (1995, 최고 2위) [ambiguous]
- GTT-0255 다시 — 육각수 (1996, 최고 2위) [matched_both]
- GTT-0263 사랑할거야 — 이상은 (1990, 최고 2위) [matched_genie_only]
- GTT-0291 사랑하지 않을거야 — 나현희 (1993, 최고 3위) [matched_both]
- GTT-0293 의미 없는 시간 — 최민수 (1995, 최고 3위) [ambiguous]
- GTT-0305 Hey Hey Hey — 자우림 (1997, 최고 3위) [matched_both]
- GTT-0326 바람난 남자 — 투투 (1995, 최고 3위) [ambiguous]
- GTT-0341 사랑이란 건 — 색종이 (1993, 최고 4위) [matched_both]
- GTT-0346 백일째 만남 — 룰라 (1994, 최고 4위) [not_found]
- GTT-0351 열여섯 스물 — 주주클럽 (1997, 최고 4위) [ambiguous]
- GTT-0366 천사의 시 — 양파 (1997, 최고 4위) [ambiguous]
- GTT-0378 그대 품에서 잠들었으면 — 박정수 (1991, 최고 4위) [matched_genie_only]
- GTT-0386 너에게로 가는 길 — 장동건 (1993, 최고 5위) [matched_both]
- GTT-0391 풍요속 빈곤 — 김부용 (1996, 최고 5위) [matched_genie_only]
- GTT-0396 아스피린 — 걸 (1996, 최고 5위) [matched_genie_only]
- GTT-0404 가솔린 — 지누션 (1997, 최고 5위) [ambiguous]
- GTT-0419 사랑의 대화 — 이정석 조갑경 (1989, 최고 5위) [ambiguous]
- GTT-0420 난 단지 나을 뿐 — 미스터 투 (1994, 최고 5위) [not_found]
- GTT-0432 폼생폼사 — 젝스키스 (1997, 최고 6위) [ambiguous]
- GTT-0435 쇼 — 김원준 (1996, 최고 6위) [ambiguous]
- GTT-0437 기다려 늑대 — 줄리엣 (1997|1998, 최고 6위) [matched_both]
- GTT-0442 미련 — 임성은 (1997|1998, 최고 6위) [matched_both]
- GTT-0447 아가씨 — 이민규 (1997, 최고 6위) [matched_both]
- GTT-0449 탤런트 — 김완선 (1996, 최고 6위) [matched_both]
- GTT-0454 사랑살이 — 한마음 (1987, 최고 6위) [matched_genie_only]
- GTT-0464 메모리즈 — 사준 (1997, 최고 7위) [matched_genie_only]
- GTT-0489 프로포즈 — 홍지호 (1997, 최고 7위) [matched_both]
- GTT-0498 아가씨 — 이민규 [4] (1997, 최고 7위) [matched_both]
- GTT-0509 파라다이스 — 모노 (1994, 최고 8위) [ambiguous]
- GTT-0511 느낌만으로 — 박지원 (1995, 최고 8위) [ambiguous]
- GTT-0519 한사람을 위한 마음 — 이오공감 (1992|1993, 최고 8위) [matched_genie_only]
- GTT-0527 바우와우 — IDOL (1996, 최고 8위) [not_found]
- GTT-0530 삼자대면 — 엄정화 (1997, 최고 8위) [matched_both]
- GTT-0540 어제와 같은 오늘 — 노이즈 (1995, 최고 8위) [ambiguous]
- GTT-0541 미련 — 임성은 [22] (1997, 최고 8위) [matched_both]
- GTT-0542 기다려 늑대 — 쥴리엣 (1997, 최고 8위) [matched_both]
- GTT-0551 지금 이대로 — US (1996, 최고 9위) [ambiguous]
- GTT-0571 내게 남은 사랑을 드릴게요 — 장혜리 (1989, 최고 9위) [ambiguous]
- GTT-0580 첫사랑 — 콜라 (1998, 최고 9위) [matched_genie_only]
- GTT-0600 캣츠 아이 — 김지현 [15] (1997, 최고 10위) [not_found]

## 검증

- CSV 행 수 603, `song_id` 중복 없음, 원본 카탈로그 순서와 일치 확인.
- 무작위 표본 12곡의 멜론/지니 링크를 다시 열어 곡명이 일치하는지 확인
  (결과는 검증 스크립트 실행 로그 참조).

## 사용법

퀴즈 앱에서는 `song_id`로 원본 카탈로그와 조인하고, 가사 힌트가 필요하면
`melon_url` 또는 `genie_url`로 링크아웃하세요. `match_status`가
`ambiguous`/`not_found`인 곡은 링크가 없으니 원본의 검색 URL을 쓰거나
수동 확인이 필요합니다. 플랫폼 곡 ID는 각 서비스의 곡 식별자이며
URL 패턴은 위 수집 방법과 같습니다.

## 한계

- 벅스 링크/ID 없음(차단). 필요하면 브라우저로 수동 확인하거나
  차단이 풀린 뒤 스크립트에 벅스 단계를 추가해야 합니다.
- 크레딧은 멜론 표기 기준이라, 멜론 미매칭 곡은 작사/작곡이 비어 있을 수 있고
  플랫폼 간 표기 차이(예명/실명 등)는 반영되지 않았습니다.
- 같은 곡의 재녹음/라이브 버전이 원곡으로 선택됐을 가능성을 완전히 배제할 수
  없어, `melon_album`/`genie_album` 컬럼으로 버전을 확인할 수 있게 했습니다.
