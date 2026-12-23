# nonsense-quiz — 넌센스 퀴즈 통합 랭킹 웹판

넌센스 3종(90년대 · 뉴밀레니엄 · MZ, 총 540문제)과 초성 퀴즈(180단어), 가요탑텐 퀴즈까지 **총 5종**의 퀴즈를 웹에서 바로 풀고 통합 랭킹을 겨루는 정적 웹사이트입니다.

## 구성

| 페이지 | 시리즈 | 문제 수 |
|---|---|---|
| [`index.html`](index.html) | 통합 랭킹 허브 (5개 퀴즈 입구) | — |
| [`quiz-1990s.html`](quiz-1990s.html) | 🕹️ 90년대 넌센스 퀴즈 — 국민 말장난·최불암·사오정 | 180문제 |
| [`quiz-2000s.html`](quiz-2000s.html) | 💿 뉴밀레니엄 넌센스 퀴즈 — 싸이월드·허무개그·아재개그 | 180문제 |
| [`quiz-modern.html`](quiz-modern.html) | 📱 MZ 넌센스 퀴즈 — 최신 말장난·밈·신조어·방송 드립 | 180문제 |
| [`quiz-choseong.html`](quiz-choseong.html) | 🔤 초성 퀴즈 — 두 글자부터 여섯 글자+까지, 주관식 | 180단어 |
| [`gayotopten.html`](gayotopten.html) | 📻 가요탑텐 퀴즈 — 1981~1998 차트 Top5 빈칸 맞히기 | 차트에서 무작위 출제 |

### 규칙

- 한 판 10문제, **1점/문제**. 레벨이 있는 퀴즈는 정답률 **50%(5문제) 이상**이면 다음 레벨 통과
- 동점이면 정답 평균 소요 시간이 짧은 쪽이 상위
- 문제당 제한 시간: 넌센스 10초 · 가요탑텐 20초 · 초성 30초(초과 시 오답 처리)
- 초성 퀴즈는 초성만 맞는 다른 단어를 쓰면 기회를 깎지 않고 힌트를 보여 줍니다

## GitHub Pages

- 라이브 URL: <https://yangkoon.github.io/nonsense-quiz/>
- `main` 브랜치 루트(`/`)를 그대로 정적 호스팅합니다. 빌드 단계는 없습니다.

## Supabase 통합 랭킹 연동 안내

기본 상태는 브라우저 `localStorage`에만 점수를 저장하는 **로컬 테스트 모드**입니다.
전 세계 플레이어가 하나의 통합 랭킹 보드를 공유하게 하려면 무료 Supabase 프로젝트로 다음 3단계를 진행하세요.

1. Supabase 프로젝트의 **SQL Editor**에서 [`supabase_schema.sql`](supabase_schema.sql)을 한 번 실행합니다. (`public.quiz_scores` 테이블과 인덱스, RLS 정책 생성)
2. Supabase **Project Settings → API**에서 **Project URL**과 **anon public key**를 복사합니다.
3. `quiz-1990s.html` · `quiz-2000s.html` · `quiz-modern.html` 세 파일 상단의 `window.GLOBAL_LEADERBOARD_CONFIG`에 값을 넣고 커밋합니다. (`quiz-choseong.html` · `gayotopten.html`은 스크립트 안의 `supabaseUrl` · `supabaseKey`)

```js
window.GLOBAL_LEADERBOARD_CONFIG = {
  SUPABASE_URL: "https://<your-project>.supabase.co",
  SUPABASE_ANON_KEY: "<your-anon-key>",
  TABLE: "quiz_scores"
};
```

두 값이 비어 있으면 자동으로 로컬 테스트 모드로 동작합니다.
